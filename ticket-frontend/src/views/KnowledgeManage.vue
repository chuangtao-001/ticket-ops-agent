<!-- 知识库管理页 —— 左侧新增表单 + 右侧知识列表 -->
<template>
  <div class="knowledge-page">
    <!-- 页面头 -->
    <div class="page-head">
      <div>
        <h2>运维知识库管理</h2>
        <p class="page-sub">新增的知识会自动向量化存入 Milvus，作为 AI Agent 的参考资料</p>
      </div>
    </div>

    <div class="knowledge-layout">
      <!-- 新增表单 -->
      <aside class="form-panel">
        <div class="panel-head">
          <span class="panel-icon"><el-icon><Plus /></el-icon></span>
          <h3>新增知识</h3>
        </div>

        <el-form :model="form" label-position="top" class="add-form" @submit.prevent>
          <el-form-item label="标题" required>
            <el-input v-model="form.title" placeholder="如：DNS 解析异常排查手册" />
          </el-form-item>
          <el-form-item label="分类">
            <el-select v-model="form.category" placeholder="选填" style="width: 100%">
              <el-option label="网络" value="network" />
              <el-option label="硬件" value="hardware" />
              <el-option label="软件" value="software" />
              <el-option label="账号" value="account" />
            </el-select>
          </el-form-item>
          <el-form-item label="内容" required>
            <el-input
              v-model="form.content"
              type="textarea"
              :rows="6"
              placeholder="填写排查步骤、处理规范等知识内容"
            />
          </el-form-item>
          <el-button type="primary" class="add-btn" @click="onAdd">
            <el-icon style="margin-right: 6px"><Plus /></el-icon>
            添加到知识库
          </el-button>
        </el-form>

        <div class="form-foot">
          <el-icon><InfoFilled /></el-icon>
          <span>添加后 AI 助手在分析工单时会自动检索匹配的知识条目。</span>
        </div>
      </aside>

      <!-- 知识列表 -->
      <section class="list-panel">
        <div class="list-head">
          <div class="list-title">
            <span class="panel-icon emerald"><el-icon><Reading /></el-icon></span>
            <h3>知识条目</h3>
            <span class="count-badge">{{ list.length }}</span>
          </div>
        </div>

        <el-table :data="list" v-loading="loading" class="knowledge-table">
          <el-table-column prop="id" label="ID" width="72">
            <template #default="{ row }">
              <span class="id-cell">#{{ row.id }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="title" label="标题" min-width="160">
            <template #default="{ row }">
              <span class="title-cell">{{ row.title }}</span>
            </template>
          </el-table-column>
          <el-table-column label="分类" width="92">
            <template #default="{ row }">
              <span v-if="row.category" :class="['cat-chip', row.category]">
                {{ categoryLabel[row.category] || row.category }}
              </span>
              <span v-else class="muted">-</span>
            </template>
          </el-table-column>
          <el-table-column prop="content" label="内容" show-overflow-tooltip min-width="180">
            <template #default="{ row }">
              <span class="content-cell">{{ row.content }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="createTime" label="创建时间" width="170">
            <template #default="{ row }">
              <span class="time-cell">{{ row.createTime }}</span>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="84" align="right">
            <template #default="{ row }">
              <el-popconfirm title="确定删除？" @confirm="onDelete(row.id)">
                <template #reference>
                  <button class="del-btn">
                    <el-icon><Delete /></el-icon>
                  </button>
                </template>
              </el-popconfirm>
            </template>
          </el-table-column>

          <template #empty>
            <el-empty description="知识库还是空的，先在左侧添加一条吧" :image-size="80" />
          </template>
        </el-table>
      </section>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { addKnowledge, listKnowledge, deleteKnowledge } from '@/api/knowledge'

// 分类中文映射
const categoryLabel = { network: '网络', hardware: '硬件', software: '软件', account: '账号' }

// 新增表单
const form = ref({ title: '', content: '', category: '' })

// 列表数据
const list = ref([])

// 加载状态
const loading = ref(false)

// 添加
const onAdd = async () => {
  if (!form.value.title || !form.value.content) {
    return ElMessage.warning('请填写标题和内容')
  }
  await addKnowledge(form.value)
  load()
  ElMessage.success('已添加')
  form.value = { title: '', content: '', category: '' }
}

// 删除
const onDelete = async (id) => {
  await deleteKnowledge(id)
  load()
  ElMessage.success('已删除')
}

// 加载知识列表
const load = async () => {
  loading.value = true
  try {
    const res = await listKnowledge()
    list.value = res
  } finally {
    loading.value = false
  }
}
onMounted(load)
</script>

<style scoped>
.knowledge-layout {
  display: grid;
  grid-template-columns: 320px minmax(0, 1fr);
  gap: 20px;
  align-items: start;
}

/* 左侧表单 */
.form-panel {
  background: #fff;
  border: 1px solid var(--line-soft);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-sm);
  padding: 22px 22px 18px;
  position: sticky;
  top: 0;
}
.panel-head {
  display: flex;
  align-items: center;
  gap: 9px;
  margin-bottom: 18px;
}
.panel-icon {
  width: 30px;
  height: 30px;
  border-radius: 9px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 15px;
  color: var(--primary-dark);
  background: var(--primary-soft);
  flex-shrink: 0;
}
.panel-icon.emerald {
  color: #047857;
  background: #d1fae5;
}
.panel-head h3 {
  font-size: 15px;
  font-weight: 700;
  color: var(--ink-900);
}
.add-form :deep(.el-form-item__label) {
  font-weight: 600;
  color: var(--ink-900);
  font-size: 13px;
  margin-bottom: 4px;
}
.add-form :deep(.el-form-item) {
  margin-bottom: 16px;
}
.add-btn {
  width: 100%;
  height: 40px;
  margin-top: 2px;
  font-weight: 600;
}
.form-foot {
  display: flex;
  align-items: flex-start;
  gap: 6px;
  margin-top: 16px;
  padding-top: 14px;
  border-top: 1px dashed var(--line);
  font-size: 12px;
  color: var(--slate-400);
  line-height: 1.6;
}
.form-foot .el-icon {
  margin-top: 2px;
  flex-shrink: 0;
  color: var(--primary);
}

/* 右侧列表 */
.list-panel {
  background: #fff;
  border: 1px solid var(--line-soft);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-sm);
  padding: 20px 22px;
  min-width: 0;
}
.list-head {
  margin-bottom: 14px;
}
.list-title {
  display: flex;
  align-items: center;
  gap: 9px;
}
.list-title h3 {
  font-size: 15px;
  font-weight: 700;
  color: var(--ink-900);
}
.count-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 22px;
  height: 22px;
  padding: 0 7px;
  border-radius: 99px;
  font-size: 12px;
  font-weight: 600;
  color: var(--primary-dark);
  background: var(--primary-soft);
}

.id-cell {
  font-family: var(--font-mono);
  font-size: 12.5px;
  font-weight: 600;
  color: var(--slate-500);
}
.title-cell {
  font-weight: 600;
  color: var(--ink-900);
}
.content-cell {
  color: var(--slate-600);
  font-size: 13px;
}
.time-cell {
  font-size: 12.5px;
  color: var(--slate-500);
  font-variant-numeric: tabular-nums;
}
.muted {
  color: var(--slate-400);
}

.cat-chip {
  display: inline-flex;
  padding: 2px 9px;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 600;
}
.cat-chip.network {
  color: #0369a1;
  background: #e0f2fe;
}
.cat-chip.hardware {
  color: #b45309;
  background: #fef3c7;
}
.cat-chip.software {
  color: #4338ca;
  background: #e0e7ff;
}
.cat-chip.account {
  color: #047857;
  background: #d1fae5;
}

.del-btn {
  width: 30px;
  height: 30px;
  border-radius: 8px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: var(--slate-400);
  transition: all 0.2s ease;
}
.del-btn:hover {
  color: var(--rose);
  background: #fef2f2;
}

@media (max-width: 1024px) {
  .knowledge-layout {
    grid-template-columns: 1fr;
  }
  .form-panel {
    position: static;
  }
}
</style>
