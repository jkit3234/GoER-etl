<%@ page language="java" contentType="text/html; charset=UTF-8" pageEncoding="UTF-8"%>
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>응급실 추천 시스템</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 600px;
            margin: 50px auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        h1 {
            color: #d32f2f;
            text-align: center;
        }
        .form-box {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        input[type="text"] {
            width: 100%;
            padding: 10px;
            margin: 10px 0;
            border: 1px solid #ddd;
            border-radius: 5px;
            font-size: 16px;
            box-sizing: border-box;
        }
        button {
            width: 100%;
            padding: 12px;
            background-color: #d32f2f;
            color: white;
            border: none;
            border-radius: 5px;
            font-size: 16px;
            cursor: pointer;
            margin-top: 10px;
        }
        button:hover {
            background-color: #b71c1c;
        }
        .gps-btn {
            background-color: #1976d2;
            margin-bottom: 10px;
        }
        .gps-btn:hover {
            background-color: #0d47a1;
        }
        label {
            font-weight: bold;
            color: #333;
        }
    </style>
</head>
<body>
    <h1>🚑 응급실 추천 시스템</h1>
    <div class="form-box">
        <p>사고 발생 위치를 입력하면 가장 가깝고 여유 있는 응급실을 추천해드립니다.</p>

        <button class="gps-btn" type="button" onclick="getLocation()">📍 현재 위치 자동 입력</button>

        <form action="/recommend" method="post">
            <label>위도 (Latitude)</label>
            <input type="text" name="lat" id="lat" placeholder="예: 37.4837" required/>

            <label>경도 (Longitude)</label>
            <input type="text" name="lon" id="lon" placeholder="예: 127.0324" required/>

            <button type="submit">🔍 응급실 추천 받기</button>
        </form>
    </div>

    <script>
        function getLocation() {
            if (navigator.geolocation) {
                navigator.geolocation.getCurrentPosition(function(position) {
                    document.getElementById('lat').value = position.coords.latitude;
                    document.getElementById('lon').value = position.coords.longitude;
                    alert('현재 위치가 입력되었습니다!');
                }, function(error) {
                    alert('위치 정보를 가져올 수 없습니다. 직접 입력해주세요.');
                });
            } else {
                alert('이 브라우저는 위치 정보를 지원하지 않습니다.');
            }
        }
    </script>
</body>
</html>
