package com.tao.ticket.service;


import cn.dev33.satoken.stp.StpUtil;
import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.tao.ticket.dto.LoginRequest;
import com.tao.ticket.dto.LoginResponse;
import com.tao.ticket.entity.User;
import com.tao.ticket.mapper.UserMapper;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;

/*
 * @Author Tao
 * @Description
 **/
@Service
public class UserService {

    @Autowired
    private UserMapper userMapper;

    @Autowired
    private PasswordEncoder passwordEncoder;

    public LoginResponse login(LoginRequest loginRequest) {
        User user = userMapper.selectOne(Wrappers.lambdaQuery(User.class).eq(User::getUsername, loginRequest.getUsername()));
        if (user == null) {
           return null;
        }
        // 密码校验：用 BCrypt 的 matches 比对（数据库存的是哈希，不是明文）。
        // 不能用 equals 直接比较——每次加密盐值随机，同一明文哈希不同，
        // 必须让 BCrypt 用「哈希里自带的盐」去重新计算再比对。
        if (!passwordEncoder.matches(loginRequest.getPassword(), user.getPassword())) {
            return null;
        }
        StpUtil.login(user.getId());
        String token = StpUtil.getTokenValue();
        return LoginResponse.form(user, token);
    }
}
