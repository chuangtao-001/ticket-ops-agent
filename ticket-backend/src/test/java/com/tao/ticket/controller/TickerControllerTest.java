package com.tao.ticket.controller;

import com.tao.ticket.common.PageData;
import com.tao.ticket.common.Result;
import com.tao.ticket.dto.TicketSubmitRequest;
import com.tao.ticket.entity.Ticket;
import com.tao.ticket.service.TicketService;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.test.util.ReflectionTestUtils;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.setup.MockMvcBuilders;

import java.util.List;

import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

/**
 * TickerController 的 Web 层测试：工单分页列表、详情、提交、处理。
 * standaloneSetup + Mock TicketService，隔离数据库和 Agent 调用。
 */
@ExtendWith(MockitoExtension.class)
class TickerControllerTest {

    @Mock
    private TicketService ticketService;

    private MockMvc mockMvc;

    @BeforeEach
    void setUp() {
        TickerController controller = new TickerController();
        ReflectionTestUtils.setField(controller, "ticketService", ticketService);
        mockMvc = MockMvcBuilders.standaloneSetup(controller).build();
    }

    @Test
    void getTicketListReturnsPageData() throws Exception {
        Ticket t = new Ticket();
        t.setId(1L);
        t.setTitle("无法连接内网");
        t.setStatus("PENDING");

        PageData<Ticket> page = new PageData<>();
        page.setTotal(1L);
        page.setList(List.of(t));
        when(ticketService.getPageData(anyInt(), anyInt(), any(), any(), any())).thenReturn(page);

        mockMvc.perform(get("/ticket").param("page", "1").param("size", "10"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.code").value(200))
                .andExpect(jsonPath("$.data.total").value(1))
                .andExpect(jsonPath("$.data.list[0].title").value("无法连接内网"));
    }

    @Test
    void getTicketDetailReturnsTicket() throws Exception {
        Ticket t = new Ticket();
        t.setId(5L);
        t.setTitle("打印机脱机");
        t.setStatus("PROCESSING");
        when(ticketService.getTicketDetail(5L)).thenReturn(t);

        mockMvc.perform(get("/ticket/5"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.id").value(5))
                .andExpect(jsonPath("$.data.status").value("PROCESSING"));
    }

    @Test
    void submitTicketCreatesNewTicket() throws Exception {
        Ticket created = new Ticket();
        created.setId(10L);
        created.setTitle("WiFi 频繁掉线");
        created.setStatus("PENDING");
        when(ticketService.submit(any(TicketSubmitRequest.class))).thenReturn(created);

        mockMvc.perform(post("/ticket")
                        .contentType("application/json")
                        .content("{\"title\":\"WiFi 频繁掉线\",\"description\":\"掉线严重\",\"faultType\":\"network\"}"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.code").value(200))
                .andExpect(jsonPath("$.data.id").value(10))
                .andExpect(jsonPath("$.data.status").value("PENDING"));
        verify(ticketService).submit(any(TicketSubmitRequest.class));
    }

    @Test
    void updateTicketReturnsResultFromService() throws Exception {
        Ticket updated = new Ticket();
        updated.setId(10L);
        updated.setStatus("RESOLVED");
        updated.setResolution("更换无线网卡驱动");
        when(ticketService.updateTicket(eq(10L), any())).thenReturn(Result.success(updated));

        mockMvc.perform(put("/ticket/10")
                        .contentType("application/json")
                        .content("{\"status\":\"RESOLVED\",\"resolution\":\"更换无线网卡驱动\"}"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.code").value(200))
                .andExpect(jsonPath("$.data.status").value("RESOLVED"))
                .andExpect(jsonPath("$.data.resolution").value("更换无线网卡驱动"));
        verify(ticketService).updateTicket(eq(10L), any());
    }
}
