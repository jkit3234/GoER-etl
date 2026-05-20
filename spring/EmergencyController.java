package com.kopo.emergency;

import java.util.HashMap;
import java.util.Map;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.client.RestTemplate;

@Controller
public class EmergencyController {

    private static final String FASTAPI_URL = "http://localhost:8000/recommend";

    @GetMapping("/emergency")
    public String index() {
        return "emergency/index";
    }

    @PostMapping("/emergency/recommend")
    public String recommend(
            @RequestParam("lat") double lat,
            @RequestParam("lon") double lon,
            Model model) {
        try {
            RestTemplate restTemplate = new RestTemplate();
            Map<String, Double> request = new HashMap<>();
            request.put("lat", lat);
            request.put("lon", lon);
            Map response = restTemplate.postForObject(FASTAPI_URL, request, Map.class);
            model.addAttribute("result", response);
            model.addAttribute("lat", lat);
            model.addAttribute("lon", lon);
        } catch (Exception e) {
            model.addAttribute("error", "추천 서비스 연결 실패: " + e.getMessage());
        }
        return "emergency/result";
    }
}