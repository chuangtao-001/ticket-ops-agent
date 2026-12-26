package com.tao.ticket.dto;


import jakarta.validation.constraints.NotBlank;
import lombok.Data;

/*
 * @Author Tao
 * @Description
 **/
@Data
public class LoginRequest {

    @NotBlank(message = "用户名不能为空")
    private String username;

    private String password;

}
