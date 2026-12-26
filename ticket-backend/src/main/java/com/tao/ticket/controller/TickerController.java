package com.tao.ticket.controller;


import cn.dev33.satoken.annotation.SaCheckRole;
import com.tao.ticket.common.PageData;
import com.tao.ticket.common.Result;
import com.tao.ticket.dto.TicketSubmitRequest;
import com.tao.ticket.dto.TicketUpdateRequest;
import com.tao.ticket.entity.Ticket;
import com.tao.ticket.service.TicketService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

/*
 * @Author Tao
 * @Description
 **/
@RestController
@RequestMapping("/ticket")
public class TickerController {

    @Autowired
    private TicketService ticketService;

    @GetMapping
    public Result<PageData<Ticket>> getTicket(Integer page, Integer size, String status, String dateFrom, String dateTo) {
        return Result.success(ticketService.getPageData(page, size, status, dateFrom, dateTo));
    }

    @GetMapping("/{id}")
    public Result<Ticket> getTicketDetail(@PathVariable Long id) {
        Ticket ticket = ticketService.getTicketDetail(id);
        return Result.success(ticket);
    }

    @PostMapping
    public Result<Ticket> submit(@RequestBody TicketSubmitRequest request) {
        return Result.success(ticketService.submit(request));
    }

    // 工单更新（处理/关闭）是管理操作，必须服务端校验 admin 角色，
    // 不能只靠前端隐藏按钮——否则任何人拿到接口地址都能改工单状态。
    @PutMapping("/{id}")
    @SaCheckRole("admin")
    public Result<Ticket> update(@PathVariable Long id, @RequestBody TicketUpdateRequest request) {
        return ticketService.updateTicket(id, request);
    }
}
