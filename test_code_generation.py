"""
测试代码生成器是否能生成正确的项目结构
"""
import os
import sys
import json
from pathlib import Path

def check_generated_code(project_dir):
    """检查生成的代码是否符合要求"""
    project_path = Path(project_dir)
    
    issues = []
    successes = []
    
    print("=" * 60)
    print("检查生成的代码结构...")
    print("=" * 60)
    
    # 1. 检查 main.py 是否在根目录
    root_main = project_path / "main.py"
    src_main = project_path / "src" / "main.py"
    
    if root_main.exists():
        successes.append("✓ main.py 在项目根目录（正确）")
    else:
        issues.append("✗ main.py 不在项目根目录")
    
    if src_main.exists():
        issues.append("✗ 发现 src/main.py（不应该存在，会导致混淆）")
    else:
        successes.append("✓ 没有 src/main.py（正确）")
    
    # 2. 检查 src/__init__.py 是否存在
    src_init = project_path / "src" / "__init__.py"
    if src_init.exists():
        successes.append("✓ src/__init__.py 存在（正确）")
    else:
        issues.append("✗ src/__init__.py 不存在（需要创建）")
    
    # 3. 检查 main.py 的导入顺序
    if root_main.exists():
        with open(root_main, 'r', encoding='utf-8') as f:
            content = f.read()
            lines = content.split('\n')
            
            # 查找关键行
            import_sys_os = False
            set_path = False
            import_src = False
            db_init_app = False
            init_db_call = False
            
            for i, line in enumerate(lines):
                if 'import sys' in line or 'import os' in line:
                    if 'sys' in line and 'os' in line:
                        import_sys_os = True
                if 'sys.path.insert' in line:
                    set_path = True
                if 'from src.models import' in line or 'from src.utils import' in line:
                    import_src = True
                if 'db.init_app(app)' in line:
                    db_init_app = True
                if 'init_db(db)' in line:
                    init_db_call = True
            
            # 检查导入顺序
            sys_os_line = None
            path_line = None
            src_import_line = None
            
            for i, line in enumerate(lines):
                if ('import sys' in line or 'import os' in line) and sys_os_line is None:
                    if 'sys' in line and 'os' in line:
                        sys_os_line = i
                if 'sys.path.insert' in line and path_line is None:
                    path_line = i
                if ('from src.models import' in line or 'from src.utils import' in line) and src_import_line is None:
                    src_import_line = i
            
            if sys_os_line is not None and path_line is not None and src_import_line is not None:
                if sys_os_line < path_line < src_import_line:
                    successes.append("✓ 导入顺序正确（sys/os -> 设置路径 -> 导入src）")
                else:
                    issues.append(f"✗ 导入顺序错误：应该在设置 sys.path 之后再导入 src 模块")
            
            # 检查数据库初始化顺序
            db_init_app_line = None
            init_db_line = None
            
            for i, line in enumerate(lines):
                if 'db.init_app(app)' in line and db_init_app_line is None:
                    db_init_app_line = i
                if 'init_db(db)' in line and init_db_line is None:
                    init_db_line = i
            
            if db_init_app_line is not None and init_db_line is not None:
                if db_init_app_line < init_db_line:
                    successes.append("✓ 数据库初始化顺序正确（db.init_app(app) -> init_db(db)）")
                else:
                    issues.append("✗ 数据库初始化顺序错误：应该先调用 db.init_app(app)，再调用 init_db(db)")
            elif not db_init_app_line:
                issues.append("✗ 缺少 db.init_app(app) 调用")
    
    # 4. 检查文件结构
    required_files = [
        "main.py",
        "src/__init__.py",
        "src/models.py",
        "src/utils.py",
        "requirements.txt",
        "README.md"
    ]
    
    for file_path in required_files:
        full_path = project_path / file_path
        if full_path.exists():
            successes.append(f"✓ {file_path} 存在")
        else:
            issues.append(f"✗ {file_path} 不存在")
    
    # 5. 尝试编译检查语法
    if root_main.exists():
        try:
            compile(open(root_main, 'r', encoding='utf-8').read(), str(root_main), 'exec')
            successes.append("✓ main.py 语法正确")
        except SyntaxError as e:
            issues.append(f"✗ main.py 语法错误: {e}")
    
    # 打印结果
    print("\n✅ 通过项：")
    for success in successes:
        print(f"  {success}")
    
    if issues:
        print("\n❌ 问题项：")
        for issue in issues:
            print(f"  {issue}")
    else:
        print("\n🎉 所有检查通过！")
    
    print("\n" + "=" * 60)
    
    return len(issues) == 0

if __name__ == "__main__":
    project_dir = "generated_code/Daily Routine Tracker"
    
    if not os.path.exists(project_dir):
        print(f"错误：项目目录不存在: {project_dir}")
        print("请先运行代码生成器生成代码")
        sys.exit(1)
    
    is_valid = check_generated_code(project_dir)
    
    if is_valid:
        print("✅ 代码结构检查通过！")
        sys.exit(0)
    else:
        print("❌ 代码结构存在问题，请检查上述问题项")
        sys.exit(1)


