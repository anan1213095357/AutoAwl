"""
AutoAwl - Flask 主应用
提供 Web 界面让用户输入控制逻辑，生成 AWL 文件
"""

from flask import Flask, render_template, request, jsonify, send_file
from awl_generator import AWLGenerator
import os
import tempfile

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024  # 最大请求大小 16KB

# 初始化 AWL 生成器
generator = AWLGenerator()


@app.route('/')
def index():
    """首页"""
    return render_template('index.html')


@app.route('/api/generate', methods=['POST'])
def generate_awl():
    """
    生成 AWL 代码 API
    
    请求体:
    {
        "input": "用户输入的自然语言描述"
    }
    
    返回:
    {
        "success": true,
        "awl_code": "生成的 AWL 代码",
        "message": "成功消息"
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'input' not in data:
            return jsonify({
                'success': False,
                'error': '请提供输入内容'
            }), 400
        
        user_input = data['input'].strip()
        
        if not user_input:
            return jsonify({
                'success': False,
                'error': '输入内容不能为空'
            }), 400
        
        # 生成 AWL 代码
        awl_code = generator.generate(user_input)
        
        return jsonify({
            'success': True,
            'awl_code': awl_code,
            'message': 'AWL 代码生成成功'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/download', methods=['POST'])
def download_awl():
    """
    下载 AWL 文件 API
    
    请求体:
    {
        "awl_code": "AWL 代码内容",
        "filename": "文件名（可选）"
    }
    
    返回: AWL 文件
    """
    try:
        data = request.get_json()
        
        if not data or 'awl_code' not in data:
            return jsonify({
                'success': False,
                'error': '请提供 AWL 代码'
            }), 400
        
        awl_code = data['awl_code']
        filename = data.get('filename', 'program.awl')
        
        # 确保文件名以 .awl 结尾
        if not filename.endswith('.awl'):
            filename += '.awl'
        
        # 创建临时文件
        temp_dir = tempfile.gettempdir()
        filepath = os.path.join(temp_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(awl_code)
        
        return send_file(
            filepath,
            as_attachment=True,
            download_name=filename,
            mimetype='text/plain'
        )
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/examples')
def get_examples():
    """获取示例输入"""
    examples = [
        {
            "title": "基本启停控制",
            "input": "当启动按钮按下时，启动电机\n当停止按钮按下时，停止电机"
        },
        {
            "title": "温度保护控制",
            "input": "当温度超过 50 度时，关闭加热器\n当温度低于 30 度时，启动加热器"
        },
        {
            "title": "急停安全控制",
            "input": "当急停按钮按下时，立即停止所有电机\n当复位按钮按下时，系统复位"
        },
        {
            "title": "顺序控制",
            "input": "当按钮 1 按下时，启动电机 1\n当电机 1 运行 5 秒后，启动电机 2\n当按钮 2 按下时，停止所有电机"
        }
    ]
    return jsonify({'examples': examples})


@app.route('/health')
def health():
    """健康检查"""
    return jsonify({'status': 'healthy', 'service': 'AutoAwl'})


if __name__ == '__main__':
    print("=" * 50)
    print("  AutoAwl - PLC AWL 自动生成器")
    print("  GitHub: https://github.com/anan1213095357/AutoAwl")
    print("=" * 50)
    print("\n服务启动中...")
    print("访问地址：http://localhost:5000")
    print("\n按 Ctrl+C 停止服务\n")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
