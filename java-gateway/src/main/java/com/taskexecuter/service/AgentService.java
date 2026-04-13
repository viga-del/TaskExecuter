package com.taskexecuter.service;

import com.taskexecuter.model.MemoryRecord;
import com.taskexecuter.model.TaskRequest;
import com.taskexecuter.model.TaskResponse;
import org.springframework.stereotype.Service;
import org.springframework.web.reactive.function.client.WebClient;
import reactor.core.publisher.Mono;

import java.util.List;
import java.util.Map;

@Service
public class AgentService {

    private final WebClient agentWebClient;

    public AgentService(WebClient agentWebClient) {
        this.agentWebClient = agentWebClient;
    }

    public TaskResponse runTask(String goal) {
        return agentWebClient.post()
            .uri("/run")
            .bodyValue(Map.of("goal", goal))
            .retrieve()
            .bodyToMono(TaskResponse.class)
            .block();
    }

    public List<MemoryRecord> getMemory(String query, int limit) {
        return agentWebClient.get()
            .uri(uriBuilder -> uriBuilder
                .path("/memory")
                .queryParam("query", query)
                .queryParam("limit", limit)
                .build())
            .retrieve()
            .bodyToFlux(MemoryRecord.class)
            .collectList()
            .block();
    }

    public Map<String, Object> checkEngineHealth() {
        return agentWebClient.get()
            .uri("/health")
            .retrieve()
            .bodyToMono(Map.class)
            .onErrorResume(e -> Mono.just(Map.of("status", "unreachable", "error", e.getMessage())))
            .block();
    }
}
