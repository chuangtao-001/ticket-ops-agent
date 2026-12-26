package com.tao.ticket.controller;


import com.tao.ticket.common.Result;
import com.tao.ticket.dto.ChatRequest;
import com.tao.ticket.dto.ChatResponse;
import com.tao.ticket.service.ChatService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

/*
 * @Author Tao
 * @Description
 **/
@RestController
@RequestMapping("/chat")
public class ChatController {

    @Autowired
    private ChatService chatService;

    @PostMapping
    public Result<ChatResponse> chat(@RequestBody ChatRequest chatRequest) {
        return chatService.chat(chatRequest);
    }

}
