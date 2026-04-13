package com.taskexecuter.controller;

import com.taskexecuter.service.AgentService;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
@RequestMapping("/api")
public class HealthController {

    private final AgentService agentService;

    public HealthController(AgentService agentService) {
        this.agentService = agentService;
    }

    @GetMapping("/health")
    public ResponseEntity<Map<String, Object>> health() {
        Map<String, Object> engineHealth = agentService.checkEngineHealth();
        return ResponseEntity.ok(Map.of(
            "gateway", "UP",
            "agentEngine", engineHealth
        ));
    }
}
