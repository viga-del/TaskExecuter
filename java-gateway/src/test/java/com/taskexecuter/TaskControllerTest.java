package com.taskexecuter;

import com.taskexecuter.model.TaskRequest;
import com.taskexecuter.service.AgentService;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.mock.mockito.MockBean;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;

import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

@SpringBootTest
@AutoConfigureMockMvc
class TaskControllerTest {

    @Autowired
    private MockMvc mockMvc;

    @MockBean
    private AgentService agentService;

    @Test
    void runTask_withBlankGoal_returnsBadRequest() throws Exception {
        mockMvc.perform(post("/api/run")
            .contentType(MediaType.APPLICATION_JSON)
            .content("{\"goal\": \"\"}"))
            .andExpect(status().isBadRequest());
    }

    @Test
    void runTask_withValidGoal_returnsOk() throws Exception {
        when(agentService.runTask(anyString())).thenReturn(null);
        mockMvc.perform(post("/api/run")
            .contentType(MediaType.APPLICATION_JSON)
            .content("{\"goal\": \"Test goal\"}"))
            .andExpect(status().isOk());
    }
}
