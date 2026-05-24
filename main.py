import ast
import os
import click
from typing import List, Dict, Any

class CodeCommenter:
    def __init__(self):
        pass

    def parse_functions(self, tree: ast.AST) -> List[Dict[str, Any]]:
        """解析AST树，提取所有函数和类的信息"""
        nodes = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                nodes.append({
                    'type': 'function',
                    'name': node.name,
                    'lineno': node.lineno,
                    'args': [arg.arg for arg in node.args.args],
                    'docstring': ast.get_docstring(node)
                })
            elif isinstance(node, ast.ClassDef):
                nodes.append({
                    'type': 'class',
                    'name': node.name,
                    'lineno': node.lineno,
                    'docstring': ast.get_docstring(node)
                })
        return nodes

    def process_file(self, file_path: str) -> str:
        """处理单个Python文件，生成带注释的代码"""
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        try:
            tree = ast.parse(content)
            nodes = self.parse_functions(tree)
            
            # 检测缺失的文档字符串
            missing_docstring = []
            for node in nodes:
                if not node['docstring']:
                    missing_docstring.append(f"{node['type']} {node['name']} at line {node['lineno']}")
            
            if missing_docstring:
                result = f"# 检测到 {len(missing_docstring)} 个缺失的文档字符串:\n"
                for item in missing_docstring:
                    result += f"- {item}\n"
                return result
            else:
                return "# 所有函数和类都已经有完整的文档字符串了！"
                
        except Exception as e:
            return f"处理文件 {file_path} 时出错: {str(e)}"

    def process_directory(self, dir_path: str) -> str:
        """处理整个目录下的所有Python文件"""
        results = []
        for root, _, files in os.walk(dir_path):
            for file in files:
                if file.endswith('.py'):
                    file_path = os.path.join(root, file)
                    results.append(f"=== 处理文件: {file_path} ===")
                    results.append(self.process_file(file_path))
                    results.append("")
        
        return "\n".join(results)

@click.command()
@click.argument('path', type=click.Path(exists=True))
def main(path):
    """
    自动检测Python代码中缺失的文档字符串，帮助快速补全代码注释
    
    PATH: 要处理的文件或目录路径
    """
    commenter = CodeCommenter()
    
    if os.path.isfile(path):
        if path.endswith('.py'):
            result = commenter.process_file(path)
        else:
            result = "错误：只支持处理Python文件"
    else:
        result = commenter.process_directory(path)
    
    print(result)

if __name__ == "__main__":
    main()
