# demo-auth-service

A tiny standard-library Python service intended for Multica's multi-agent feature demo.

## What is included

- `GET /health` endpoint
- in-memory user storage helper
- placeholder auth helpers for future registration work
- unit tests that pass on the initial scaffold

## Run locally

```bash
python3 app.py
```

The server listens on `http://127.0.0.1:8000`.

## Run tests

```bash
python3 -m unittest discover -s tests
```

## Suggested demo issue

```text
标题：feat: 实现用户注册接口
描述：
需要一个 /register 接口，接受 email 和 password，
校验格式后写入数据库，返回 JWT token。
仓库：<repo-url>
验证方式：
- python3 -m unittest discover -s tests
```
