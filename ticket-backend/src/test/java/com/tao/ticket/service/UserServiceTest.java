package com.tao.ticket.service;

import cn.dev33.satoken.stp.StpUtil;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.tao.ticket.dto.LoginRequest;
import com.tao.ticket.dto.LoginResponse;
import com.tao.ticket.entity.User;
import com.tao.ticket.mapper.UserMapper;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.MockedStatic;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.security.crypto.password.PasswordEncoder;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.*;

/**
 * UserService 单元测试：登录逻辑（用户名不存在 / 密码错误 / 登录成功）。
 * - Mock UserMapper，不连真实 MySQL
 * - Mock StpUtil 静态方法，不依赖 Sa-Token 上下文
 */
@ExtendWith(MockitoExtension.class)
class UserServiceTest {

    @Mock
    private UserMapper userMapper;

    @Mock
    private PasswordEncoder passwordEncoder;

    @InjectMocks
    private UserService userService;

    private User mockUser() {
        User u = new User();
        u.setId(3L);
        u.setUsername("admin");
        // 存的是 BCrypt 哈希（测试里用占位串，校验走 mock 的 passwordEncoder.matches）
        u.setPassword("$2b$10$hashed-placeholder");
        u.setRealName("王五");
        u.setRole("admin");
        return u;
    }

    @Test
    void loginReturnsNullWhenUserNotExists() {
        when(userMapper.selectOne(any(LambdaQueryWrapper.class))).thenReturn(null);

        LoginRequest req = new LoginRequest();
        req.setUsername("ghost");
        req.setPassword("whatever");

        assertNull(userService.login(req), "用户不存在时应返回 null");
        verify(userMapper).selectOne(any(LambdaQueryWrapper.class));
    }

    @Test
    void loginReturnsNullWhenPasswordWrong() {
        when(userMapper.selectOne(any(LambdaQueryWrapper.class))).thenReturn(mockUser());
        when(passwordEncoder.matches(eq("wrong-password"), anyString())).thenReturn(false);

        LoginRequest req = new LoginRequest();
        req.setUsername("admin");
        req.setPassword("wrong-password");

        assertNull(userService.login(req), "密码错误时应返回 null");
        verify(passwordEncoder).matches(eq("wrong-password"), anyString());
    }

    @Test
    void loginSucceedsAndReturnsToken() {
        when(userMapper.selectOne(any(LambdaQueryWrapper.class))).thenReturn(mockUser());
        when(passwordEncoder.matches(eq("admin123"), anyString())).thenReturn(true);

        LoginRequest req = new LoginRequest();
        req.setUsername("admin");
        req.setPassword("admin123");

        // 静态 Mock StpUtil：不初始化真实 Sa-Token 上下文，直接指定 loginId 和 token
        try (MockedStatic<StpUtil> stp = mockStatic(StpUtil.class)) {
            stp.when(() -> StpUtil.getLoginIdAsLong()).thenReturn(3L);
            stp.when(StpUtil::getTokenValue).thenReturn("mock-jwt-token");

            LoginResponse resp = userService.login(req);

            assertNotNull(resp, "密码正确应返回登录响应");
            assertEquals(3L, resp.getId());
            assertEquals("admin", resp.getUsername());
            assertEquals("admin", resp.getRole());
            assertEquals("王五", resp.getRealName());
            assertEquals("mock-jwt-token", resp.getToken());
            stp.verify(() -> StpUtil.login(3L));
        }
    }
}
