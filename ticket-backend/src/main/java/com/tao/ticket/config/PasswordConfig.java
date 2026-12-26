package com.tao.ticket.config;


import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;

/*
 * @Author Tao
 * @Description 密码加密配置：暴露 BCryptPasswordEncoder 给登录校验使用。
 *               BCrypt 特性：每次加密自动生成随机盐，同一明文每次哈希结果不同，
 *               校验用 matches(raw, hash) 而非字符串相等，不可逆、防彩虹表。
 **/
@Configuration
public class PasswordConfig {

    @Bean
    public PasswordEncoder passwordEncoder() {
        // strength=10 是 BCrypt 的默认工作因子（2^10 轮），兼顾安全与登录耗时
        return new BCryptPasswordEncoder(10);
    }
}
