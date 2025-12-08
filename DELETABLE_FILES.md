# 可删除文件列表（不影响运行）

## 📋 分类说明

### ✅ 可以安全删除的文件

#### 1. 示例文件（Example Files）
这些是学习和演示用的示例代码，不影响系统运行：
- `example_mcp_host.py` - MCP Host 使用示例
- `example_agents_with_external_mcp.py` - Agent 使用外部 MCP 工具示例
- `example_mcp_lifecycle.py` - MCP 生命周期管理示例
- `example_usage.py` - 完整系统使用示例（但这是程序化使用的参考，建议保留）

#### 2. 测试文件（Test Files）
这些是测试脚本，不影响主系统运行：
- `test_code_generation.py`
- `test_generated_app.py`
- `test_prompt_storage.py`
- `quick_test.py` - 快速测试脚本

#### 3. 生成的代码和测试（Generated Code）
这些是系统生成的输出，可以重新生成：
- `generated_code/` - 整个目录（生成的应用程序代码）
- `generated_tests/` - 整个目录（生成的测试代码）

#### 4. 文档文件（Documentation）
文档不影响代码运行：
- `README.md` - 项目文档（但建议保留用于说明）
- `Description.txt` - 项目描述
- `FILES_FOR_REVIEWER.txt` - 审查文件列表

#### 5. 打包和审查文件（Review Package）
用于打包审查的文件：
- `review_package/` - 整个目录（审查包）
- `create_review_package.py` - 创建审查包的脚本

#### 6. 运行时生成的数据文件（Runtime Data）
这些文件会在运行时重新生成：
- `data/database.db` - 数据库文件（会重新创建）
- `usage_report.json` - 使用统计报告（会重新生成）

#### 7. 遗留/兼容文件（Legacy/Compatibility）
如果只使用新版本，这些可以删除：
- `mcp/client.py` - 旧版 MCP Client（已迁移到 agent_messaging）
- `mcp/server.py` - 旧版 MCP Server（已迁移到 agent_messaging）
- `mcp/protocol.py` - 旧版协议（已迁移到 agent_messaging）
- `agents/base_agent.py` - 旧版 BaseAgent（如果只用 BaseAgentV3）
- `agents/base_agent_v2.py` - 旧版 BaseAgentV2（如果只用 BaseAgentV3）
- `mcp/compat.py` - 兼容层（如果不需要向后兼容）
- `mcp/multi_agent_adapter.py` - 适配器（如果不需要）
- `mcp/tool_registry.py` - 工具注册（仅在示例中使用）

**注意**：删除遗留文件前，请确认：
- 没有其他代码导入这些模块
- 不需要向后兼容旧代码

#### 8. 其他辅助文件
- `fix_generated_code.py` - 修复生成代码的脚本
- `config.py` - 配置文件（如果未使用）
- `notes/` - 笔记目录
- `python` - 可能是误创建的文件

---

## ❌ 不能删除的核心文件

### 必需的核心模块
- `main.py` - 主入口文件
- `ui/web_ui.py` - Streamlit UI
- `agents/` - 所有 Agent 实现（除了旧版 base_agent.py 和 base_agent_v2.py）
- `mcp/` - MCP 框架核心（除了旧版和兼容文件）
- `agent_messaging/` - Agent 通信系统
- `utils/` - 工具类
- `tracking/` - 使用追踪

### 必需的配置文件
- `requirements.txt` - Python 依赖
- `.env` - 环境变量（包含 API Key）

---

## 🗑️ 快速删除命令

### Windows PowerShell
```powershell
# 删除示例文件
Remove-Item example_*.py, quick_test.py

# 删除测试文件
Remove-Item test_*.py

# 删除生成的代码
Remove-Item -Recurse -Force generated_code, generated_tests

# 删除审查包
Remove-Item -Recurse -Force review_package
Remove-Item create_review_package.py

# 删除文档（可选）
Remove-Item Description.txt, FILES_FOR_REVIEWER.txt

# 删除运行时数据（会重新生成）
Remove-Item data/database.db, usage_report.json

# 删除遗留文件（谨慎！）
Remove-Item mcp/client.py, mcp/server.py, mcp/protocol.py
Remove-Item agents/base_agent.py, agents/base_agent_v2.py
Remove-Item mcp/compat.py, mcp/multi_agent_adapter.py, mcp/tool_registry.py
```

### Linux/Mac
```bash
# 删除示例文件
rm example_*.py quick_test.py

# 删除测试文件
rm test_*.py

# 删除生成的代码
rm -rf generated_code generated_tests

# 删除审查包
rm -rf review_package
rm create_review_package.py

# 删除文档（可选）
rm Description.txt FILES_FOR_REVIEWER.txt

# 删除运行时数据
rm data/database.db usage_report.json

# 删除遗留文件（谨慎！）
rm mcp/client.py mcp/server.py mcp/protocol.py
rm agents/base_agent.py agents/base_agent_v2.py
rm mcp/compat.py mcp/multi_agent_adapter.py mcp/tool_registry.py
```

---

## ⚠️ 注意事项

1. **备份重要数据**：删除前建议先备份
2. **测试运行**：删除后运行 `python main.py` 或 `streamlit run ui/web_ui.py` 确保系统正常
3. **遗留文件**：删除 `mcp/client.py`、`mcp/server.py` 等遗留文件前，确认没有代码依赖它们
4. **生成的代码**：删除 `generated_code/` 和 `generated_tests/` 后，系统会重新生成
5. **数据库文件**：删除 `data/database.db` 后，系统会重新创建，但会丢失历史数据

---

## 📊 删除后的影响

| 文件类型 | 删除影响 | 是否可以恢复 |
|---------|---------|------------|
| 示例文件 | 无影响 | 可以从 Git 恢复 |
| 测试文件 | 无法运行测试 | 可以从 Git 恢复 |
| 生成的代码 | 需要重新生成应用 | 可以重新生成 |
| 文档文件 | 缺少文档说明 | 可以从 Git 恢复 |
| 遗留文件 | 可能破坏向后兼容 | 可以从 Git 恢复 |
| 数据库文件 | 丢失历史数据 | 无法恢复（但可重新创建） |

---

## ✅ 推荐删除清单（最小化）

如果只想保留核心功能，可以删除：

1. ✅ 所有 `example_*.py` 文件
2. ✅ 所有 `test_*.py` 文件
3. ✅ `quick_test.py`
4. ✅ `generated_code/` 目录
5. ✅ `generated_tests/` 目录
6. ✅ `review_package/` 目录
7. ✅ `create_review_package.py`
8. ✅ `Description.txt`
9. ✅ `FILES_FOR_REVIEWER.txt`
10. ✅ `usage_report.json`（运行时重新生成）

**保留**：
- `README.md`（文档）
- `example_usage.py`（程序化使用参考）
- 所有核心代码文件

