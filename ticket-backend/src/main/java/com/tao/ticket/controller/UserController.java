package com.tao.ticket.controller;


import cn.dev33.satoken.annotation.SaIgnore;
import com.tao.ticket.common.Result;
import com.tao.ticket.dto.LoginRequest;
import com.tao.ticket.dto.LoginResponse;
import com.tao.ticket.service.UserService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

/*
 * @Author Tao
 * @Description
 **/
@RestController
@RequestMapping("/user")
public class UserController {


    @Autowired
    private UserService userService;

    @RequestMapping("/login")
    @SaIgnore
    public Result<LoginResponse> login(@RequestBody LoginRequest loginRequest) {
        return Result.success(userService.login(loginRequest));
    }

}
