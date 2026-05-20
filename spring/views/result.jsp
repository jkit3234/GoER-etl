<%@ page language="java" contentType="text/html; charset=UTF-8" pageEncoding="UTF-8"%>
<%@ page import="java.util.*" %>
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>응급실 추천 결과</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 700px;
            margin: 50px auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        h1 { color: #d32f2f; text-align: center; }
        h2 { color: #333; border-bottom: 2px solid #d32f2f; padding-bottom: 5px; }
        .card {
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            margin-bottom: 20px;
        }
        .recommend {
            border-left: 5px solid #d32f2f;
        }
        .alternative {
            border-left: 5px solid #1976d2;
        }
        .info { color: #555; margin: 5px 0; }
        .grade {
            display: inline-block;
            padding: 3px 10px;
            border-radius: 10px;
            font-weight: bold;
            color: white;
        }
        .여유 { background-color: #4caf50; }
        .보통 { background-color: #ff9800; }
        .혼잡 { background-color: #f44336; }
        .포화 { background-color: #7b1fa2; }
        .back-btn {
            display: block;
            text-align: center;
            padding: 12px;
            background-color: #333;
            color: white;
            text-decoration: none;
            border-radius: 5px;
            margin-top: 20px;
        }
        .error { color: red; font-weight: bold; }
    </style>
</head>
<body>
    <h1>🚑 응급실 추천 결과</h1>

    <% if (request.getAttribute("error") != null) { %>
        <div class="card">
            <p class="error">❌ <%= request.getAttribute("error") %></p>
        </div>
    <% } else { %>
        <%
            Map result = (Map) request.getAttribute("result");
            Map 추천병원 = (Map) result.get("추천병원");
            List 대안병원 = (List) result.get("대안병원");
        %>

        <% if (추천병원 != null) { %>
        <div class="card recommend">
            <h2>✅ 추천 응급실</h2>
            <p class="info"><strong>🏥 <%= 추천병원.get("병원명") %></strong></p>
            <p class="info">📍 <%= 추천병원.get("주소") %></p>
            <p class="info">📞 <%= 추천병원.get("전화번호") %></p>
            <p class="info">📏 거리: <%= 추천병원.get("거리") %></p>
            <p class="info">혼잡도: <span class="grade <%= 추천병원.get("혼잡도") %>"><%= 추천병원.get("혼잡도") %></span></p>
        </div>
        <% } %>

        <% if (대안병원 != null && !대안병원.isEmpty()) { %>
        <div class="card alternative">
            <h2>🔄 대안 응급실</h2>
            <% for (Object obj : 대안병원) {
                Map h = (Map) obj;
            %>
            <p class="info">🏥 <strong><%= h.get("병원명") %></strong>
               | <%= h.get("거리") %>
               | <span class="grade <%= h.get("혼잡도") %>"><%= h.get("혼잡도") %></span>
            </p>
            <p class="info">📍 <%= h.get("주소") %></p>
            <hr/>
            <% } %>
        </div>
        <% } %>
    <% } %>

    <a href="/" class="back-btn">← 다시 검색하기</a>
</body>
</html>
