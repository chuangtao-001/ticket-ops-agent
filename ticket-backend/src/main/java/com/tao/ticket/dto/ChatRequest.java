package com.tao.ticket.dto;


import lombok.Data;

/*
 * @Author Tao
 * @Description
 **/
@Data
public class ChatRequest {
    private String sessionId;
    private String message;
}
