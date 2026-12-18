## D.4 必须做的三件事

```bash
# 1) 开 2GB Swap —— 不是当内存用，是防 OOM Killer 直接杀进程
fallocate -l 2G /swapfile && chmod 600 /swapfile
mkswap /swapfile && swapon /swapfile
echo '/swapfile none swap sw 0 0' >> /etc/fstab
sysctl -w vm.swappiness=10      # 平时尽量不用 swap，只在救命时兜底
echo 'vm.swappiness=10' >> /etc/sysctl.conf

# 2) 每个容器都设硬内存上限（已写进 docker-compose.yml）
#    Qdrant 512m 且禁用 swap —— 让它 OOM 重启，好过把整机拖垮

# 3) 绝对不要在这台机器上跑 Ollama / 任何本地大模型
#    7B 模型 CPU 推理单条 30–60 秒，且必然挤爆内存
```

