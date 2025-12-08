"""
创建评审文件包
将核心文件复制到review_package目录供老师评审
"""

import os
import shutil
from pathlib import Path

# 创建评审包目录
review_dir = Path("review_package")
if review_dir.exists():
    shutil.rmtree(review_dir)
review_dir.mkdir()

# 核心文件列表
core_files = [
    # MCP实现
    "mcp/protocol_v2.py",
    "mcp/server_v2.py",
    "mcp/client_v2.py",
    "mcp/host.py",
    "mcp/multi_agent_mcp_manager.py",
    "mcp/agent_mcp_access.py",
    
    # 外部MCP服务器
    "mcp/external_servers/__init__.py",
    "mcp/external_servers/filesystem_server.py",
    "mcp/external_servers/database_server.py",
    "mcp/external_servers/sentry_server.py",
    "mcp/external_servers/github_server.py",
    
    # Agent实现
    "agents/base_agent_v2.py",
    "agents/coordinator.py",
    "agents/code_agent.py",
    "agents/test_agent.py",
    "agents/planner_agent.py",
    "agents/verifier_agent.py",
    
    # 示例
    "example_agents_with_external_mcp.py",
    
    # 文档
    "MULTI_AGENT_MCP_ARCHITECTURE.md",
    "FOR_REVIEWER.md",
    "FILES_FOR_REVIEWER.txt",
]

# 复制文件
for file_path in core_files:
    src = Path(file_path)
    if src.exists():
        # 保持目录结构
        dst = review_dir / file_path
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        print(f"✓ Copied: {file_path}")
    else:
        print(f"✗ Not found: {file_path}")

# 创建README
readme_content = """# Multi-Agent System with MCP - 评审文件包

## 📋 文件说明

本目录包含用于评审的核心文件，证明项目实现了：
1. Multi-Agent System（多智能体系统）
2. MCP Integration（Model Context Protocol集成）

## 🎯 快速评审路径

1. 先看：`FOR_REVIEWER.md` - 评审指南
2. 再看：`example_agents_with_external_mcp.py` - 完整示例
3. 然后：查看`mcp/`目录下的MCP实现
4. 最后：查看`agents/`目录下的多Agent实现

## ✅ 关键检查点

- Multi-Agent System：查看`agents/coordinator.py`
- MCP标准方法：查看`mcp/server_v2.py`第143-185行
- Agent使用MCP：查看`example_agents_with_external_mcp.py`

## 📝 运行示例

```bash
python example_agents_with_external_mcp.py
```

## 📚 详细说明

请查看`FOR_REVIEWER.md`获取详细的评审指南。
"""

with open(review_dir / "README.md", "w", encoding="utf-8") as f:
    f.write(readme_content)

print(f"\n✅ Review package created in: {review_dir}")
print(f"📁 Total files: {len([f for f in review_dir.rglob('*.py')])} Python files")
print(f"📄 Total files: {len([f for f in review_dir.rglob('*') if f.is_file()])} files")

