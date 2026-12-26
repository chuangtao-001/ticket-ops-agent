"""
种子数据生成 + 导入脚本（面试素材：演示"造数据 -> 写 MySQL -> 同步 Milvus"的完整链路）

做什么：
1. 读取《运维知识库管理.xlsx》的 20 条真实条目，并把中文分类映射为代码用的英文分类
2. 基于真实条目扩展生成到约 60 条知识库（覆盖 network/hardware/software/account 四类）
3. 生成 40 条不同状态、不同类型的工单（PENDING/PROCESSING/RESOLVED/CLOSED）
4. 清空旧的测试假数据，把新数据写入 MySQL（ticket_agent 库）
5. 用项目的 Ollama 向量模型把知识库和工单同步到 Milvus

用法：
    cd ticket-agent
    .venv/Scripts/python.exe scripts/seed_data.py              # 全量导入（MySQL + Milvus）
    .venv/Scripts/python.exe scripts/seed_data.py --mysql-only # 只写 MySQL
    .venv/Scripts/python.exe scripts/seed_data.py --milvus-only # 只同步 Milvus（需 MySQL 已有数据）

依赖：openpyxl（读 Excel）、pymysql（写 MySQL）、项目 .venv 里的 langchain/pymilvus
"""
import argparse
import json
import os
import random
import sys
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# 优先加载项目根目录的 .env，让 DB_PASSWORD 等敏感配置从环境变量注入
from dotenv import load_dotenv
load_dotenv(ROOT / ".env")

EXCEL_PATH = Path(r"D:/BaiduNetdiskDownload/资料/运维知识库管理.xlsx")

# 中文分类 -> 代码/数据库使用的英文分类
CATEGORY_MAP = {"网络": "network", "硬件": "hardware", "软件": "software", "账号": "account"}

# 数据库连接信息：密码等敏感项从环境变量读取，绝不硬编码进脚本。
#   DB_HOST / DB_PORT / DB_USER / DB_PASSWORD / DB_NAME
# 未设置时回退到本地默认值（仅主机/端口/库名这类非敏感项有默认值，
# 密码必须显式提供，避免把凭据写死在代码里）。
MYSQL = dict(
    host=os.getenv("DB_HOST", "127.0.0.1"),
    port=int(os.getenv("DB_PORT", "3306")),
    user=os.getenv("DB_USER", "root"),
    password=os.getenv("DB_PASSWORD", ""),
    database=os.getenv("DB_NAME", "ticket_agent"),
    charset="utf8mb4",
)


def load_excel_knowledge():
    """读 Excel 的 20 条真实运维知识条目。"""
    import openpyxl
    wb = openpyxl.load_workbook(EXCEL_PATH, data_only=True)
    ws = wb["运维知识库"]
    rows = []
    for title, cat, content in ws.iter_rows(min_row=2, values_only=True):
        if not title:
            continue
        rows.append({
            "title": str(title).strip(),
            "category": CATEGORY_MAP.get(str(cat).strip(), "software"),
            "content": str(content).strip(),
        })
    return rows


# ----------------------------------------------------------------------
# 扩展条目：基于真实运维场景补充，让知识库达到 ~60 条、四类分布均匀
# 每条 (标题, 分类, 内容)
# ----------------------------------------------------------------------
EXTRA_KNOWLEDGE = [
    ("无法访问共享打印机", "hardware", "1. 确认打印机已开机且未缺纸卡纸；\n2. 检查打印服务器共享名是否正确；\n3. 使用 \\\\打印服务器IP 直接访问共享；\n4. 重新安装网络打印机驱动并设为默认。"),
    ("电脑蓝屏代码 0x0000001A 处理", "hardware", "1. 记录蓝屏错误码与触发场景；\n2. 内存条重新插拔或用 MemTest86 检测；\n3. 更新主板 BIOS 与芯片组驱动；\n4. 若反复出现，更换内存条后观察。"),
    ("硬盘异响/读写变慢排查", "hardware", "1. 备份重要数据，避免数据丢失；\n2. 用 CrystalDiskInfo 查看 SMART 健康状态；\n3. 检查是否有坏道，必要时更换硬盘；\n4. 清理磁盘碎片、检查是否接近满盘。"),
    ("显示器花屏/闪屏处理", "hardware", "1. 更换视频线（HDMI/DP）测试；\n2. 降低分辨率和刷新率；\n3. 更新显卡驱动；\n4. 外接其他显示器交叉验证是否显示器故障。"),
    ("笔记本风扇异响/过热", "hardware", "1. 清理风扇与散热口灰尘；\n2. 更换硅脂；\n3. 用 HWMonitor 查看 CPU 温度；\n4. 避免长时间高负载，必要时加散热底座。"),
    ("U盘无法识别", "hardware", "1. 换 USB 接口（优先插主机后置接口）；\n2. 在设备管理器中卸载并重新扫描设备；\n3. 检查磁盘管理是否显示但无盘符，手动分配盘符；\n4. 在其他电脑交叉验证 U盘是否损坏。"),
    ("IP 地址冲突排查", "network", "1. 执行 arp -a 查看是否存在相同 IP；\n2. 释放并续租地址：ipconfig /release 与 /renew；\n3. 检查是否有人手动设置了重复静态 IP；\n4. 在 DHCP 服务器中绑定 IP 与 MAC。"),
    ("内网访问外网速度慢", "network", "1. 测速确认是内网还是出口带宽瓶颈；\n2. 检查代理/网关配置；\n3. 排查是否有异常进程占用带宽；\n4. 联系网络管理员检查出口链路。"),
    ("无法 ping 通网关", "network", "1. 确认网线/WiFi 已连接；\n2. ipconfig 查看 IP 与子网掩码是否正确；\n3. 检查防火墙是否禁用了 ICMP；\n4. 重启网卡或交换机端口后重试。"),
    ("邮件附件无法下载", "network", "1. 检查附件大小是否超出邮箱限制；\n2. 更换浏览器或清除缓存后重试；\n3. 使用网页版邮箱下载；\n4. 让发件人分卷压缩后重新发送。"),
    ("远程桌面连接失败", "network", "1. 确认远程主机已开启远程桌面；\n2. 检查 3389 端口是否放行；\n3. 确认账号在 Remote Desktop Users 组；\n4. 检查网络是否可达（ping / telnet 端口）。"),
    ("VPN 频繁掉线", "network", "1. 检查本地网络稳定性；\n2. 更换 VPN 协议（如从 UDP 切 TCP）；\n3. 关闭占用大量带宽的进程；\n4. 联系 VPN 管理员确认服务端状态。"),
    ("DNS 解析异常导致网页打不开", "network", "1. nslookup 检查域名解析是否正常；\n2. 更换公共 DNS（如 114.114.114.114）；\n3. ipconfig /flushdns 清空 DNS 缓存；\n4. 检查 hosts 文件是否被篡改。"),
    ("共享文件夹无访问权限", "network", "1. 确认账号在共享权限列表内；\n2. 检查 NTFS 权限与共享权限取交集；\n3. 使用正确格式访问 \\\\服务器\\共享名；\n4. 清除 Windows 凭据管理器中旧凭据。"),
    ("Wi-Fi 已连接但无法上网", "network", "1. 检查是否获取到有效 IP（非 169.254 开头）；\n2. ping 网关确认链路；\n3. 检查 DNS 配置；\n4. 忘记网络后重新连接输入密码。"),
    ("Excel 打开文件提示格式错误", "software", "1. 使用 Excel 的「打开并修复」功能；\n2. 尝试用 WPS 或其他版本打开；\n3. 从文件历史版本恢复；\n4. 用第三方修复工具导出数据。"),
    ("Office 激活提示非正版", "software", "1. 检查系统时间是否正确；\n2. 确认使用的账号是否有授权；\n3. 重新输入产品密钥或登录企业账号；\n4. 联系 IT 管理员确认许可证。"),
    ("软件卸载后残留无法重装", "software", "1. 使用控制面板正常卸载；\n2. 用 Geek Uninstaller 清理残留注册表；\n3. 删除安装目录下的残留文件夹；\n4. 重启后再安装。"),
    ("浏览器崩溃/网页卡死", "software", "1. 禁用所有扩展后逐一排查；\n2. 清除浏览器缓存与 Cookie；\n3. 升级浏览器到最新版本；\n4. 重置浏览器设置或重新安装。"),
    ("系统更新失败错误 0x80070002", "software", "1. 运行 Windows 更新疑难解答；\n2. 清空软件分发缓存（ SoftwareDistribution ）；\n3. 检查系统时间与时区；\n4. 手动下载并安装更新包。"),
    ("杀毒软件误报正常程序", "software", "1. 核对程序来源是否可信；\n2. 将程序加入杀毒软件白名单；\n3. 提交误报样本给安全厂商；\n4. 定期更新病毒库。"),
    ("Java 环境变量配置无效", "software", "1. 确认 JAVA_HOME 指向 JDK 根目录；\n2. 检查 Path 中是否包含 %JAVA_HOME%\\bin；\n3. 重新打开命令行使环境变量生效；\n4. java -version 验证。"),
    ("企业微信无法登录", "software", "1. 检查网络与代理设置；\n2. 确认账号密码正确、未被锁定；\n3. 清除客户端缓存或重装；\n4. 联系管理员确认账号状态。"),
    ("打印机驱动安装失败", "software", "1. 下载与系统位数匹配（x86/x64）的驱动；\n2. 以管理员身份运行安装程序；\n3. 先卸载旧驱动再安装；\n4. 从打印机官网下载完整驱动包。"),
    ("域账号密码到期修改流程", "account", "1. 在域环境中按 Ctrl+Alt+Del 修改密码；\n2. 密码需满足复杂度要求（长度/大小写/数字/符号）；\n3. 修改后同步更新邮箱、VPN 等客户端密码；\n4. 若已过期无法登录，联系 IT 管理员重置。"),
    ("邮箱容量已满无法收发", "account", "1. 清理收件箱与已发送的大附件邮件；\n2. 删除本地归档释放服务器空间；\n3. 申请扩容邮箱配额；\n4. 设置邮件规则自动归档旧邮件。"),
    ("无法访问业务系统提示无权限", "account", "1. 确认账号角色是否具备该系统权限；\n2. 在 OA 提交权限申请单；\n3. 等待主管与系统管理员审批；\n4. 审批通过后重新登录生效。"),
    ("账号异地登录被锁定", "account", "1. 确认是否本人异地登录（出差/旅行）；\n2. 联系 IT 管理员核实登录日志；\n3. 修改密码并开启二次验证；\n4. 如非本人操作立即上报安全事件。"),
    ("共享盘账号权限变更流程", "account", "1. 在 OA 提交共享盘权限变更单；\n2. 说明需访问的目录与权限级别（读/写）；\n3. 经数据负责人审批；\n4. IT 管理员变更后通知用户验证。"),
    ("离职交接账号处理", "account", "1. 提交离职流程并列出名下系统账号；\n2. IT 禁用账号但保留邮件归档；\n3. 回收共享盘与业务系统权限；\n4. 交接完成后注销账号。"),
    ("新员工邮箱开通流程", "account", "1. HR 入职流程中提交邮箱开通申请；\n2. IT 创建邮箱账号并分配初始密码；\n3. 员工首次登录修改密码；\n4. 配置邮箱客户端（Outlook/企业微信）。"),
    ("VPN 账号申请与开通", "account", "1. 在 OA 提交 VPN 访问申请；\n2. 说明使用场景与所需访问的内网资源；\n3. 主管审批后 IT 开通；\n4. 领取账号并通过 VPN 客户端测试。"),
]


def build_knowledge(real_rows):
    """合并 Excel 真实条目 + 扩展条目，生成最终知识库列表。"""
    items = list(real_rows)
    for title, cat, content in EXTRA_KNOWLEDGE:
        items.append({"title": title, "category": cat, "content": content})
    # 去重（按标题）
    seen, unique = set(), []
    for it in items:
        if it["title"] not in seen:
            seen.add(it["title"])
            unique.append(it)
    return unique


def build_tickets(knowledge, count=40):
    """基于知识库主题生成工单，状态/类型分布均匀。"""
    statuses = ["PENDING", "PROCESSING", "RESOLVED", "CLOSED"]
    submitters = [1, 2]          # 员工账号（employee / employee2）
    assignees = [3]              # admin
    tickets = []
    random.seed(42)              # 固定种子，可复现
    pool = knowledge[:]
    for i in range(count):
        k = pool[i % len(pool)]
        status = statuses[i % 4]
        now = datetime.now() - timedelta(days=random.randint(0, 30))
        ticket = {
            "title": k["title"],
            "description": k["content"][:200],
            "category": k["category"],
            "status": status,
            "submitter_id": random.choice(submitters),
            "assignee_id": 3 if status in ("PROCESSING", "RESOLVED", "CLOSED") else None,
            "resolution": "已按知识库指引处理并恢复。" if status in ("RESOLVED", "CLOSED") else None,
            "create_time": now,
            "update_time": now + timedelta(hours=2),
        }
        tickets.append(ticket)
    return tickets


def write_mysql(knowledge, tickets):
    """清空旧测试数据并写入新知识库/工单。"""
    import pymysql
    conn = pymysql.connect(**MYSQL, autocommit=False)
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM t_knowledge")
            cur.execute("DELETE FROM t_ticket")
            # 重置自增 id，让 id 从 1 开始，与 Milvus 的 item_id 对应
            cur.execute("ALTER TABLE t_knowledge AUTO_INCREMENT = 1")
            cur.execute("ALTER TABLE t_ticket AUTO_INCREMENT = 1")

            for k in knowledge:
                cur.execute(
                    "INSERT INTO t_knowledge (title, content, category, creator_id, create_time, update_time) "
                    "VALUES (%s, %s, %s, %s, NOW(), NOW())",
                    (k["title"], k["content"], k["category"], 3),
                )
                k["id"] = cur.lastrowid

            for t in tickets:
                cur.execute(
                    "INSERT INTO t_ticket (title, description, fault_type, status, submitter_id, assignee_id, "
                    "resolution, create_time, update_time) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                    (t["title"], t["description"], t["category"], t["status"], t["submitter_id"],
                     t["assignee_id"], t["resolution"], t["create_time"], t["update_time"]),
                )
                t["id"] = cur.lastrowid
        conn.commit()
        print(f"[MySQL] 写入知识库 {len(knowledge)} 条，工单 {len(tickets)} 条")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def sync_milvus(knowledge, tickets):
    """用项目自己的向量存储把知识库和工单同步到 Milvus。"""
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
    from app.vector_store import get_milvus_store
    from pymilvus import MilvusClient

    host, port = os.getenv("MILVUS_HOST"), os.getenv("MILVUS_PORT")
    mc = MilvusClient(uri=f"http://{host}:{port}")
    # Milvus 的 delete 不支持空 filter，不能"删除全部"；直接 drop 集合，
    # 后面 get_milvus_store() 检测到集合不存在会自动按当前 schema(1024 维)重建。
    for name in (os.getenv("MILVUS_KNOWLEDGE"), os.getenv("MILVUS_TICKET")):
        if mc.has_collection(name):
            mc.drop_collection(name)
            print(f"[Milvus] 已删除旧集合 {name}，将由项目代码自动重建")

    ks = get_milvus_store(os.getenv("MILVUS_KNOWLEDGE"))
    for i, k in enumerate(knowledge, 1):
        ks.insert(k["id"], k["title"], k["content"], k["category"])
        if i % 10 == 0:
            print(f"[Milvus] knowledge {i}/{len(knowledge)}")

    ts = get_milvus_store(os.getenv("MILVUS_TICKET"))
    for i, t in enumerate(tickets, 1):
        ts.insert(t["id"], t["title"], t["description"], t["category"])
        if i % 10 == 0:
            print(f"[Milvus] ticket {i}/{len(tickets)}")
    print(f"[Milvus] 同步完成：knowledge {len(knowledge)}，ticket {len(tickets)}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mysql-only", action="store_true", help="只写 MySQL，不同步 Milvus")
    parser.add_argument("--milvus-only", action="store_true", help="只同步 Milvus（需 MySQL 已有数据）")
    args = parser.parse_args()

    # 只要涉及 MySQL 写入/读取，就必须提供数据库密码（环境变量 DB_PASSWORD 或 .env）
    if not MYSQL["password"]:
        print("[错误] 未提供数据库密码。请在 .env 或环境变量中设置 DB_PASSWORD，"
              "或运行时传入：DB_PASSWORD=xxx python scripts/seed_data.py")
        sys.exit(1)

    real = load_excel_knowledge()
    print(f"[Excel] 读取真实条目 {len(real)} 条")
    knowledge = build_knowledge(real)
    tickets = build_tickets(knowledge)
    print(f"[Plan] 知识库 {len(knowledge)} 条，工单 {len(tickets)} 条")

    if not args.milvus_only:
        write_mysql(knowledge, tickets)
        # 把 MySQL 生成的 id 存成 json，供 milvus-only 复用
        (ROOT / "scripts" / ".seed_ids.json").write_text(
            json.dumps({"knowledge": [k["id"] for k in knowledge],
                        "tickets": [t["id"] for t in tickets]}), encoding="utf-8")
    if not args.mysql_only:
        if args.milvus_only:
            # 从 MySQL 读回数据（含 id），保证 item_id 与 MySQL 一致
            import pymysql
            conn = pymysql.connect(**MYSQL, cursorclass=pymysql.cursors.DictCursor)
            with conn.cursor() as cur:
                cur.execute("SELECT id,title,content,category FROM t_knowledge ORDER BY id")
                knowledge = cur.fetchall()
                cur.execute("SELECT id,title,description,fault_type FROM t_ticket ORDER BY id")
                tickets = [{"id": r["id"], "title": r["title"],
                            "description": r["description"], "category": r["fault_type"]} for r in cur.fetchall()]
            conn.close()
        sync_milvus(knowledge, tickets)


if __name__ == "__main__":
    main()
