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
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.MockedStatic;
import org.mockito.junit.jupiter.MockitoExtension;

import java.util.List;
import java.util.Map;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;

/**
 * TicketService 单元测试：工单分页列表、提交（含 Agent 分析结果回填）、管理员处理。
 * Mock TicketMapper / AgentClient / StpUtil，不连 MySQL、不连 Agent 服务。
 */
@ExtendWith(MockitoExtension.class)
class TicketServiceTest {

    @Mock
    private TicketMapper ticketMapper;
    @Mock
    private AgentClient agentClient;
    @InjectMocks
    private TicketService ticketService;

    @Test
    void getPageDataFiltersByStatus() {
        Page<Ticket> page = new Page<>(1, 10);
        page.setTotal(1);
        Ticket t = new Ticket();
        t.setId(1L);
        t.setTitle("内网不通");
        t.setStatus("PENDING");
        page.setRecords(List.of(t));

        when(ticketMapper.selectPage(any(Page.class), any(QueryWrapper.class))).thenReturn(page);

        PageData<Ticket> data = ticketService.getPageData(1, 10, "PENDING", null, null);

        assertEquals(1L, data.getTotal());
        assertEquals(1, data.getList().size());
        assertEquals("内网不通", data.getList().get(0).getTitle());
        verify(ticketMapper).selectPage(any(Page.class), any(QueryWrapper.class));
    }

    @Test
    void submitCreatesTicketAndFillsAiAnalysis() {
        TicketSubmitRequest req = new TicketSubmitRequest();
        req.setTitle("无法连接内网");
        req.setDescription("网线插着但上不了内网");
        req.setFaultType("network");

        // Agent 返回的 AI 分析结果
        AIAnalyzeResponse aiResp = new AIAnalyzeResponse();
        aiResp.setSimilarTickets("相似工单");
        aiResp.setSimilarKnowledge("知识库参考");
        aiResp.setFaultType("network");
        aiResp.setSuggestion("检查网关");
        Object agentResult = JSON.parseObject(JSON.toJSONString(aiResp));

        when(ticketMapper.insert(any(Ticket.class))).thenReturn(1);
        when(agentClient.analyzeTicket(any(Ticket.class))).thenReturn(agentResult);

        try (MockedStatic<StpUtil> stp = mockStatic(StpUtil.class)) {
            stp.when(StpUtil::getLoginIdAsLong).thenReturn(2L);

            Ticket result = ticketService.submit(req);

            assertNotNull(result);
            assertEquals("无法连接内网", result.getTitle());
            assertEquals("PENDING", result.getStatus());
            assertEquals(2L, result.getSubmitterId());
            assertEquals("检查网关", result.getAiSuggestion());
            assertEquals("network", result.getFaultType());
            assertEquals("相似工单", result.getSimilarTickets());
            assertEquals("知识库参考", result.getSimilarKnowledge());
        }
        // insert 一次建单 + updateById 一次回填 AI 结果
        verify(ticketMapper, times(1)).insert(any(Ticket.class));
        verify(ticketMapper, times(1)).updateById(any(Ticket.class));
        verify(agentClient).analyzeTicket(any(Ticket.class));
    }

    @Test
    void updateTicketSetsResolutionAndSyncsToAgent() {
        Ticket existing = new Ticket();
        existing.setId(5L);
        existing.setTitle("打印机脱机");
        existing.setDescription("无法打印");
        existing.setStatus("PENDING");
        existing.setFaultType("hardware");

        TicketUpdateRequest req = new TicketUpdateRequest();
        req.setStatus("RESOLVED");
        req.setResolution("重启打印服务后恢复");

        when(ticketMapper.selectById(5L)).thenReturn(existing);
        when(ticketMapper.updateById(any(Ticket.class))).thenReturn(1);
        when(agentClient.updateTicket(any(Ticket.class))).thenReturn(true);

        Result<Ticket> result = ticketService.updateTicket(5L, req);

        assertEquals(200, result.getCode());
        assertEquals("RESOLVED", result.getData().getStatus());
        assertEquals("重启打印服务后恢复", result.getData().getResolution());
        verify(ticketMapper).selectById(5L);
        verify(ticketMapper).updateById(any(Ticket.class));
        verify(agentClient).updateTicket(any(Ticket.class));
    }
}
