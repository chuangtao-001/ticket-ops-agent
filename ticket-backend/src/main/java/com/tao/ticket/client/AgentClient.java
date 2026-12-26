package com.tao.ticket.client;


import com.tao.ticket.dto.ChatRequest;
import com.tao.ticket.dto.KnowledgeAddRequest;
import com.tao.ticket.entity.Ticket;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.ResponseEntity;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClientException;
import org.springframework.web.client.RestTemplate;

import java.util.HashMap;
import java.util.Map;


/*
 * @Author Tao
 * @Description
 **/
@Component
public class AgentClient {

    @Value("${agent.base-url}")
    private String baseUrl;

    /** Agent 调用重试次数（不含首次） */
    @Value("${agent.retry:1}")
    private int maxRetries;

    private final RestTemplate restTemplate;

    /**
     * 构造时给 RestTemplate 配置连接/读超时。
     * 关键：Agent 分析要走大模型（DeepSeek）+ 向量检索，可能几十秒；
     * 若不设超时，Agent 一旦卡住，后端调用线程会无限期阻塞，
     * 连累整个工单提交请求挂死。这里给一个明确的读超时上限。
     */
    public AgentClient() {
        SimpleClientHttpRequestFactory factory = new SimpleClientHttpRequestFactory();
        factory.setConnectTimeout(3_000);   // 连接超时 3s
        factory.setReadTimeout(60_000);     // 读超时 60s（大模型分析可能较慢）
        this.restTemplate = new RestTemplate(factory);
    }

    /**
     * 调用 AI agent 服务分析工单，失败时按配置重试。
     *
     * @param ticket
     * @return
     */
    public Object analyzeTicket(Ticket ticket) {
        return callWithRetry(() -> restTemplate.postForEntity(
                baseUrl + "/analyze", ticket, Object.class).getBody(), "analyzeTicket");
    }

    public Boolean addKnowledge(KnowledgeAddRequest request) {
        ResponseEntity<Boolean> result = restTemplate.postForEntity(baseUrl + "/knowledge/add", request, Boolean.class);
        return result.getBody();
    }

    public Boolean deleteKnowledge(Long id) {
        restTemplate.delete(baseUrl + "/knowledge/" + id);
        return true;
    }

    public Object chat(ChatRequest chatRequest) {
        Map<String, String> param = new HashMap<>();
        param.put("session_id", chatRequest.getSessionId());
        param.put("message", chatRequest.getMessage());
        ResponseEntity<Object> result = restTemplate.postForEntity(baseUrl + "/chat", param, Object.class);
        return result.getBody();
    }

    public Boolean updateTicket(Ticket ticket) {
        Map<String, Object> param = new HashMap<>();
        param.put("item_id", ticket.getId());
        param.put("title", ticket.getTitle());
        param.put("description", ticket.getDescription());
        param.put("resolution", ticket.getResolution());
        param.put("fault_type", ticket.getFaultType());
        ResponseEntity<Boolean> result = restTemplate.postForEntity(baseUrl + "/ticket", param, Boolean.class);
        return result.getBody();
    }

    /**
     * 带重试的调用封装：网络抖动/瞬时超时时重试 maxRetries 次，
     * 全失败后抛出异常，由调用方做失败补偿（避免静默吞掉错误）。
     */
    private Object callWithRetry(java.util.function.Supplier<Object> call, String op) {
        int attempt = 0;
        while (true) {
            try {
                return call.get();
            } catch (RestClientException e) {
                attempt++;
                if (attempt > maxRetries) {
                    throw e;
                }
                // 简单退避：重试前短暂等待，避免瞬时故障时立刻重试雪上加霜
                try {
                    Thread.sleep(200L * attempt);
                } catch (InterruptedException ie) {
                    Thread.currentThread().interrupt();
                    throw e;
                }
            }
        }
    }
}
