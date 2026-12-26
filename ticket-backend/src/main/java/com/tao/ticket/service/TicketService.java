package com.tao.ticket.service;


import cn.dev33.satoken.stp.StpUtil;
import com.alibaba.fastjson2.JSON;
import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.tao.ticket.client.AgentClient;
import com.tao.ticket.common.PageData;
import com.tao.ticket.common.Result;
import com.tao.ticket.dto.AIAnalyzeResponse;
import com.tao.ticket.dto.TicketSubmitRequest;
import com.tao.ticket.dto.TicketUpdateRequest;
import com.tao.ticket.entity.Ticket;
import com.tao.ticket.mapper.TicketMapper;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;

/*
 * @Author Tao
 * @Description
 **/
@Slf4j
@Service
public class TicketService {

    @Autowired
    private TicketMapper ticketMapper;

    @Autowired
    private AgentClient agentClient;

    public PageData<Ticket> getPageData(int page, int size, String status, String dateFrom, String dateTo) {
        QueryWrapper<Ticket> queryWrapper = new QueryWrapper<Ticket>();
        if (status != null && !status.equals("")) {
            queryWrapper.eq("status", status);
        }
        if (dateFrom != null && !dateFrom.equals("")) {
            queryWrapper.ge("create_date", dateFrom + " 00:00:00");
        }
        if (dateTo != null && !dateTo.equals("")) {
            queryWrapper.le("create_date", dateTo + " 23:59:59");
        }
        Page<Ticket> ticketPage = ticketMapper.selectPage(new Page<>(page, size), queryWrapper);
        PageData<Ticket> pageData = new PageData<>();
        pageData.setTotal(ticketPage.getTotal());
        pageData.setList(ticketPage.getRecords());
        return pageData;
    }


    public Ticket getTicketDetail(Long ticketId) {
        Ticket ticket = ticketMapper.selectById(ticketId);
        return ticket;
    }


    public Ticket submit(TicketSubmitRequest request) {
        Ticket ticket = new Ticket();
        ticket.setTitle(request.getTitle());
        ticket.setDescription(request.getDescription());
        ticket.setFaultType(request.getFaultType());
        ticket.setStatus("PENDING");
        ticket.setSubmitterId(StpUtil.getLoginIdAsLong());
        ticket.setCreateTime(LocalDateTime.now());
        ticket.setUpdateTime(LocalDateTime.now());
        ticketMapper.insert(ticket);

        // 调用 AI agent 分析：这里不再同步阻塞整个提交请求。
        // Agent 内部走大模型 + 向量检索，可能很慢或超时；若同步等结果，
        // 外部服务抖动会直接拖垮工单提交。改为：
        //   - 先落库（工单已存在，用户不会丢单）
        //   - 调 Agent 分析（有超时 + 重试）
        //   - 成功则回填建议；失败则标记「分析失败，待人工」，工单仍保持 PENDING 可被处理
        try {
            Object result = agentClient.analyzeTicket(ticket);
            AIAnalyzeResponse response = JSON.parseObject(JSON.toJSONString(result), AIAnalyzeResponse.class);
            if (response != null && response.getSuggestion() != null) {
                ticket.setSimilarTickets(response.getSimilarTickets());
                ticket.setSimilarKnowledge(response.getSimilarKnowledge());
                ticket.setFaultType(response.getFaultType());
                ticket.setAiSuggestion(response.getSuggestion());
            } else {
                // Agent 返回了但内容异常，标记失败
                markAnalyzeFailed(ticket);
            }
        } catch (Exception e) {
            // 失败补偿：分析失败不阻断提交，工单落库后标记「待人工」，管理员仍可处理
            log.warn("AI 分析失败，工单 {} 标记为待人工处理：{}", ticket.getId(), e.getMessage());
            markAnalyzeFailed(ticket);
        }
        ticketMapper.updateById(ticket);
        return ticket;
    }

    /**
     * AI 分析失败时的补偿标记：不抛异常、不改动用户提交的内容，
     * 只在工单上留下一个明确的「分析失败」状态，方便管理员识别并人工介入。
     */
    private void markAnalyzeFailed(Ticket ticket) {
        ticket.setAiSuggestion("AI 分析暂时不可用，请人工排查处理。");
        if (ticket.getFaultType() == null || ticket.getFaultType().isEmpty()) {
            ticket.setFaultType("unknown");
        }
    }


    public Result<Ticket> updateTicket(Long id, TicketUpdateRequest req) {
        Ticket ticket = ticketMapper.selectById(id);
        ticket.setResolution(req.getResolution());
        ticket.setStatus(req.getStatus());
        ticketMapper.updateById(ticket);
        Boolean ok = agentClient.updateTicket(ticket);
        log.info("update ticket ok:{}", ok);
        return Result.success(ticket);

    }

}
