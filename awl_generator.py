"""
AWL (Statement List) 文件生成器
将自然语言描述转换为 PLC AWL 代码
"""

import re
from datetime import datetime
from typing import List, Dict, Tuple


class AWLGenerator:
    """AWL 代码生成器"""
    
    def __init__(self):
        # 输入/输出地址映射
        self.input_map = {}  # 输入名称 -> 地址 (如 "按钮1" -> "I0.0")
        self.output_map = {}  # 输出名称 -> 地址 (如 "电机1" -> "Q0.0")
        self.memory_map = {}  # 中间变量 -> 地址 (如 "温度超限" -> "M0.0")
        
        # 地址计数器
        self.input_counter = 0
        self.output_counter = 0
        self.memory_counter = 0
        
        # 生成的网络列表
        self.networks = []
        
    def _get_input_address(self, name: str) -> str:
        """获取或分配输入地址"""
        if name not in self.input_map:
            byte = self.input_counter // 8
            bit = self.input_counter % 8
            self.input_map[name] = f"I{byte}.{bit}"
            self.input_counter += 1
        return self.input_map[name]
    
    def _get_output_address(self, name: str) -> str:
        """获取或分配输出地址"""
        if name not in self.output_map:
            byte = self.output_counter // 8
            bit = self.output_counter % 8
            self.output_map[name] = f"Q{byte}.{bit}"
            self.output_counter += 1
        return self.output_map[name]
    
    def _get_memory_address(self, name: str) -> str:
        """获取或分配中间变量地址"""
        if name not in self.memory_map:
            byte = self.memory_counter // 8
            bit = self.memory_counter % 8
            self.memory_map[name] = f"M{byte}.{bit}"
            self.memory_counter += 1
        return self.memory_map[name]
    
    def _parse_condition(self, text: str) -> List[Dict]:
        """解析条件语句"""
        conditions = []
        
        # 常见条件模式
        patterns = [
            (r'当\s*(.+?)\s*按下', 'press', 'input'),
            (r'当\s*(.+?)\s*松开', 'release', 'input'),
            (r'当\s*(.+?)\s*超过\s*(\d+)', 'greater', 'analog'),
            (r'当\s*(.+?)\s*低于\s*(\d+)', 'less', 'analog'),
            (r'当\s*(.+?)\s*等于\s*(\d+)', 'equal', 'analog'),
            (r'(.+?)\s*按下时', 'press', 'input'),
            (r'(.+?)\s*动作', 'active', 'input'),
            (r'如果\s*(.+?)', 'condition', 'input'),
        ]
        
        for pattern, cond_type, input_type in patterns:
            match = re.search(pattern, text)
            if match:
                groups = match.groups()
                conditions.append({
                    'type': cond_type,
                    'device': groups[0].strip(),
                    'value': groups[1] if len(groups) > 1 else None,
                    'input_type': input_type
                })
                break
        
        return conditions
    
    def _parse_action(self, text: str) -> List[Dict]:
        """解析动作语句"""
        actions = []
        
        patterns = [
            (r'启动\s*(.+?)', 'start', 'output'),
            (r'开启\s*(.+?)', 'start', 'output'),
            (r'打开\s*(.+?)', 'start', 'output'),
            (r'关闭\s*(.+?)', 'stop', 'output'),
            (r'停止\s*(.+?)', 'stop', 'output'),
            (r'复位\s*(.+?)', 'reset', 'output'),
            (r'置位\s*(.+?)', 'set', 'output'),
            (r'立即停止\s*(.+?)', 'emergency_stop', 'output'),
            (r'所有\s*(.+?)', 'all', 'output'),
        ]
        
        for pattern, action_type, output_type in patterns:
            matches = re.findall(pattern, text)
            for device in matches:
                actions.append({
                    'type': action_type,
                    'device': device.strip(),
                    'output_type': output_type
                })
        
        return actions
    
    def _generate_network(self, network_num: int, conditions: List[Dict], 
                          actions: List[Dict], description: str) -> str:
        """生成单个网络代码"""
        lines = []
        lines.append(f"NETWORK {network_num}: {description}")
        lines.append("")
        
        # 生成条件逻辑
        for i, cond in enumerate(conditions):
            if cond['input_type'] == 'input':
                addr = self._get_input_address(cond['device'])
                if cond['type'] in ['press', 'active', 'condition']:
                    lines.append(f"A     {addr}    // {cond['device']}")
                elif cond['type'] == 'release':
                    lines.append(f"N     {addr}    // {cond['device']}松开")
            elif cond['input_type'] == 'analog':
                addr = f"IW{len(self.input_map)}"  # 模拟量输入
                lines.append(f"L     {addr}    // {cond['device']}")
                lines.append(f"L     {cond['value']}")
                if cond['type'] == 'greater':
                    lines.append(f">I")
                elif cond['type'] == 'less':
                    lines.append(f"<I")
                elif cond['type'] == 'equal':
                    lines.append(f"==I")
                mem_addr = self._get_memory_address(f"{cond['device']}条件")
                lines.append(f"=     {mem_addr}    // 条件标志")
                lines.append(f"A     {mem_addr}")
        
        # 生成动作逻辑
        for action in actions:
            if action['type'] == 'all':
                # 停止所有输出
                for dev, addr in self.output_map.items():
                    lines.append(f"R     {addr}    // 停止{dev}")
            else:
                addr = self._get_output_address(action['device'])
                if action['type'] in ['start', 'set']:
                    lines.append(f"S     {addr}    // 启动{action['device']}")
                elif action['type'] in ['stop', 'reset', 'emergency_stop']:
                    lines.append(f"R     {addr}    // 停止{action['device']}")
                elif action['type'] == 'stop':
                    lines.append(f"=     {addr}    // {action['device']}")
        
        return "\n".join(lines)
    
    def generate(self, user_input: str) -> str:
        """
        根据用户输入生成 AWL 代码
        
        Args:
            user_input: 用户自然语言描述
            
        Returns:
            生成的 AWL 代码字符串
        """
        self.networks = []
        self.input_map = {}
        self.output_map = {}
        self.memory_map = {}
        self.input_counter = 0
        self.output_counter = 0
        self.memory_counter = 0
        
        # 按行分割输入
        lines = user_input.strip().split('\n')
        network_num = 1
        
        # 文件头
        awl_code = []
        awl_code.append("// ============================================")
        awl_code.append("// AutoAwl Generated Program")
        awl_code.append(f"// Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        awl_code.append("// GitHub: https://github.com/anan1213095357/AutoAwl")
        awl_code.append("// ============================================")
        awl_code.append("")
        
        # 处理每一行
        for line in lines:
            line = line.strip()
            if not line or line.startswith('//') or line.startswith('#'):
                continue
            
            # 解析条件和动作
            conditions = self._parse_condition(line)
            actions = self._parse_action(line)
            
            if conditions or actions:
                # 生成网络描述
                description = line[:50] + "..." if len(line) > 50 else line
                network_code = self._generate_network(network_num, conditions, actions, description)
                awl_code.append(network_code)
                awl_code.append("")
                network_num += 1
        
        # 如果没有解析出任何内容，生成默认示例
        if network_num == 1:
            awl_code.append("// 未识别到有效控制逻辑，以下是示例程序")
            awl_code.append("")
            awl_code.append("NETWORK 1: 示例 - 启动保持电路")
            awl_code.append("A     I0.0    // 启动按钮")
            awl_code.append("O     Q0.0    // 自锁")
            awl_code.append("A     I0.1    // 停止按钮（常闭）")
            awl_code.append("=     Q0.0    // 输出线圈")
            awl_code.append("")
            awl_code.append("NETWORK 2: 示例 - 定时器")
            awl_code.append("A     I0.2    // 触发信号")
            awl_code.append("L     S5T#5S  // 5秒定时")
            awl_code.append("SD    T1      // 接通延时定时器")
            awl_code.append("A     T1")
            awl_code.append("=     Q0.1    // 定时输出")
        
        return "\n".join(awl_code)
    
    def save_to_file(self, content: str, filename: str = "program.awl") -> str:
        """
        将 AWL 代码保存到文件
        
        Args:
            content: AWL 代码内容
            filename: 文件名
            
        Returns:
            文件完整路径
        """
        import os
        output_dir = os.path.join(os.path.dirname(__file__), 'output')
        os.makedirs(output_dir, exist_ok=True)
        
        filepath = os.path.join(output_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return filepath


# 测试
if __name__ == "__main__":
    generator = AWLGenerator()
    
    test_input = """
    当按钮1按下时，启动电机1
    当温度超过50度时，关闭电机1
    当急停按钮按下时，立即停止所有电机
    """
    
    awl_code = generator.generate(test_input)
    print(awl_code)
