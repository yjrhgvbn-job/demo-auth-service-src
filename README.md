# demo-auth-service

A tiny standard-library Python service intended for Multica's multi-agent feature demo.

## What is included

- `GET /health` endpoint
- `POST /register` endpoint that normalizes email, stores a password hash, and returns a token
- in-memory user storage helper
- standard-library auth helpers for registration work
- unit tests covering health checks, registration, storage, and security helpers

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
校验格式后写入数据库，返回 `token` 字段；该 token 由规范化后的 email 通过 `create_token` 生成。
仓库：<repo-url>
验证方式：
- python3 -m unittest discover -s tests
```
