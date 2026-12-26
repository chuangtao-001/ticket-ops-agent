package com.tao.ticket.controller;

import com.tao.ticket.dto.LoginResponse;
import com.tao.ticket.service.UserService;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.setup.MockMvcBuilders;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

/**
 * UserController 的 Web 层测试：/user/login。
 * 用 standaloneSetup 只加载 Controller，不加载 SaTokenConfig 拦截器，
 * 避免测试被 token 拦截；Mock UserService 隔离数据库与登录态。
 */
@ExtendWith(MockitoExtension.class)
class UserControllerTest {

    @Mock
    private UserService userService;

    private MockMvc mockMvc;

    @BeforeEach
    void setUp() {
        UserController controller = new UserController();
        // UserController 用 @Autowired 字段注入，测试里手动塞 mock
        org.springframework.test.util.ReflectionTestUtils.setField(controller, "userService", userService);
        mockMvc = MockMvcBuilders.standaloneSetup(controller).build();
    }

    @Test
    void loginReturnsSuccessWithUserInfo() throws Exception {
        LoginResponse resp = new LoginResponse();
        resp.setId(3L);
        resp.setUsername("admin");
        resp.setRealName("王五");
        resp.setRole("admin");
        resp.setToken("mock-token");
        when(userService.login(any())).thenReturn(resp);

        mockMvc.perform(post("/user/login")
                        .contentType("application/json")
                        .content("{\"username\":\"admin\",\"password\":\"admin123\"}"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.code").value(200))
                .andExpect(jsonPath("$.msg").value("ok"))
                .andExpect(jsonPath("$.data.username").value("admin"))
                .andExpect(jsonPath("$.data.role").value("admin"))
                .andExpect(jsonPath("$.data.token").value("mock-token"));
    }

    @Test
    void loginWithBadCredentialsReturnsNullData() throws Exception {
        when(userService.login(any())).thenReturn(null);

        mockMvc.perform(post("/user/login")
                        .contentType("application/json")
                        .content("{\"username\":\"admin\",\"password\":\"wrong\"}"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.code").value(200))
                .andExpect(jsonPath("$.data").doesNotExist());
    }
}
