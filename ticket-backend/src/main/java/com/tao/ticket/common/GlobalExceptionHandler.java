package com.tao.ticket.common;


import cn.dev33.satoken.exception.NotLoginException;
import cn.dev33.satoken.exception.NotRoleException;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

/*
 * @Author Tao
 * @Description
 **/
@RestControllerAdvice
public class GlobalExceptionHandler {

    @ExceptionHandler(value = IllegalArgumentException.class)
    public Result<Void> handleIllegal(IllegalArgumentException e) {
        return Result.error(400, e.getMessage());
    }

    // 未登录/无效 token：HTTP 状态码必须是 401（而不是 200 + body code），
    // 这样前端响应拦截器才能靠 status===401 触发「清除本地登录态并跳回登录页」。
    // 若只返回 200 + body 里的 code，前端会误以为请求成功、token 过期后无法自动登出。
    @ExceptionHandler(value = NotLoginException.class)
    public ResponseEntity<Result<Void>> handleNotLoginException(NotLoginException e) {
        return ResponseEntity.status(HttpStatus.UNAUTHORIZED)
                .body(Result.error(401, e.getMessage()));
    }

    // 角色/权限不足：返回 403（已登录但无权限），与 401（未登录）语义区分。
    // @SaCheckRole("admin") 校验失败会抛 NotRoleException，这里转成 403 响应。
    @ExceptionHandler(value = NotRoleException.class)
    public ResponseEntity<Result<Void>> handleNotRoleException(NotRoleException e) {
        return ResponseEntity.status(HttpStatus.FORBIDDEN)
                .body(Result.error(403, "无权限执行此操作，需要管理员角色"));
    }

    @ExceptionHandler(value = Exception.class)
    public Result<Void> handleException(Exception e) {
        e.printStackTrace();
        return Result.error("服务器内部异常:" + e.getMessage());
    }


}
