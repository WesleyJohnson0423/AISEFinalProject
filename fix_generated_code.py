"""
临时脚本：修复生成的代码文件
将 JSON 格式的 main.py 解析并提取为实际的文件
"""
import json
import re
import os
from pathlib import Path

def fix_generated_code():
    project_dir = Path("generated_code/Daily Routine Tracker")
    main_py_path = project_dir / "main.py"
    
    if not main_py_path.exists():
        print("main.py 文件不存在")
        return
    
    # 读取文件内容
    with open(main_py_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 清理 markdown 代码块标记
    cleaned = content.strip()
    cleaned = re.sub(r'^```json\s*', '', cleaned, flags=re.MULTILINE)
    cleaned = re.sub(r'^```\s*', '', cleaned, flags=re.MULTILINE)
    cleaned = re.sub(r'```\s*$', '', cleaned, flags=re.MULTILINE)
    cleaned = cleaned.strip()
    
    # 提取 JSON - 使用更精确的方法
    # 找到第一个 { 和最后一个 }
    start_idx = cleaned.find('{')
    end_idx = cleaned.rfind('}')
    
    if start_idx == -1 or end_idx == -1 or end_idx <= start_idx:
        print("未找到有效的 JSON 内容")
        return
    
    json_str = cleaned[start_idx:end_idx+1]
    
    # 尝试修复常见的 JSON 转义问题
    # 将未转义的双引号在字符串值中修复
    # 这是一个简化的修复，可能不适用于所有情况
    def fix_json_escapes(s):
        # 在字符串值中，将 \" 替换为 \\"
        # 但需要小心不要破坏 JSON 结构
        # 简单方法：使用正则表达式找到字符串值并修复
        result = []
        i = 0
        in_string = False
        escape_next = False
        
        while i < len(s):
            char = s[i]
            
            if escape_next:
                result.append(char)
                escape_next = False
            elif char == '\\':
                result.append(char)
                escape_next = True
            elif char == '"' and not escape_next:
                in_string = not in_string
                result.append(char)
            elif in_string and char == '\n':
                # 在字符串中的换行应该被转义
                result.append('\\n')
            else:
                result.append(char)
            
            i += 1
        
        return ''.join(result)
    
    # 尝试解析 JSON
    try:
        code_dict = json.loads(json_str)
    except json.JSONDecodeError as e:
        print(f"JSON 解析错误: {e}")
        print(f"错误位置: 第 {e.lineno} 行, 第 {e.colno} 列")
        
        # 尝试使用更宽松的方法：逐行解析或使用 ast
        # 由于 JSON 中有 Python 代码字符串，转义可能很复杂
        # 让我们尝试手动提取每个文件
        
        print("\n尝试手动提取文件...")
        code_dict = {}
        
        # 使用正则表达式提取每个文件
        # 模式: "filepath": "content"
        pattern = r'"([^"]+)":\s*"((?:[^"\\]|\\.)*)"'
        matches = re.finditer(pattern, json_str, re.DOTALL)
        
        for match in matches:
            filepath = match.group(1)
            file_content = match.group(2)
            # 处理转义字符
            file_content = file_content.replace('\\n', '\n')
            file_content = file_content.replace('\\"', '"')
            file_content = file_content.replace('\\t', '\t')
            file_content = file_content.replace('\\\\', '\\')
            code_dict[filepath] = file_content
        
        if not code_dict:
            print("手动提取也失败了")
            return
    
    print(f"\n找到 {len(code_dict)} 个文件:")
    for filepath in code_dict.keys():
        print(f"  - {filepath}")
    
    # 保存所有文件
    saved_count = 0
    for filepath, file_content in code_dict.items():
        # 规范化路径
        filepath = filepath.replace('\\', '/')
        full_path = project_dir / filepath
        full_path = full_path.resolve()
        
        # 安全检查：确保文件在项目目录内
        project_dir_resolved = project_dir.resolve()
        try:
            full_path.relative_to(project_dir_resolved)
        except ValueError:
            print(f"警告：跳过项目目录外的文件: {filepath}")
            continue
        
        # 创建目录
        full_path.parent.mkdir(parents=True, exist_ok=True)
        
        # 写入文件
        with open(full_path, 'w', encoding='utf-8') as f:
            f.write(file_content)
        
        print(f"✓ 已保存: {filepath}")
        saved_count += 1
    
    print(f"\n成功保存 {saved_count} 个文件")
    
    # 备份并删除旧的 main.py（如果它是 JSON 格式）
    if content.strip().startswith('```json') or content.strip().startswith('{'):
        # 备份原文件
        backup_path = project_dir / "main.py.backup"
        with open(backup_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"\n已备份原 main.py 到 {backup_path}")
        
        # 如果 src/main.py 存在，则删除根目录的 main.py
        if (project_dir / "src" / "main.py").exists():
            try:
                main_py_path.unlink()
                print("已删除根目录的 main.py（实际代码在 src/main.py）")
            except:
                print("无法删除根目录的 main.py，请手动删除")

if __name__ == "__main__":
    fix_generated_code()
