"""
几何图形生成器：根据题目中的figure描述，用matplotlib生成配图。
供 worksheet_template.py 调用。
"""
import os

os.environ.setdefault('MPLCONFIGDIR', '/tmp/matplotlib')
os.makedirs(os.environ['MPLCONFIGDIR'], exist_ok=True)

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.font_manager import FontProperties

# 用FontProperties直接指定中文字体文件
_FONT_PATH = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
_FP = FontProperties(fname=_FONT_PATH, size=10)
_FP_SMALL = FontProperties(fname=_FONT_PATH, size=9)
_FP_TITLE = FontProperties(fname=_FONT_PATH, size=11)

plt.rcParams['axes.unicode_minus'] = False


def _unit(params):
    return params.get('unit', '米')


def _label(value, unit):
    return f'{value}{unit}'


def draw_rect_in_rect(params, output_path):
    """大矩形中挖小矩形（大减小面积题）"""
    ow, oh = params['outer_w'], params['outer_h']
    iw, ih = params['inner_w'], params['inner_h']
    ix = params.get('inner_x', (ow - iw) / 2)
    iy = params.get('inner_y', (oh - ih) / 2)
    shade = params.get('shade', 'outside')
    labels = params.get('labels', {})
    unit = _unit(params)

    fig, ax = plt.subplots(1, 1, figsize=(3.5, 3))
    outer = patches.Rectangle((0, 0), ow, oh, linewidth=1.5, edgecolor='black', facecolor='lightyellow')
    ax.add_patch(outer)
    inner_color = 'white' if shade == 'outside' else 'lightblue'
    inner = patches.Rectangle((ix, iy), iw, ih, linewidth=1.5, edgecolor='black', facecolor=inner_color, linestyle='--')
    ax.add_patch(inner)

    # 外矩形尺寸标注
    ax.text(ow/2, -0.4, _label(ow, unit), fontproperties=_FP, ha='center', va='top')
    ax.text(-0.6, oh/2, _label(oh, unit), fontproperties=_FP, ha='right', va='center', rotation=90)
    # 内矩形尺寸标注
    ax.text(ix + iw/2, iy - 0.4, _label(iw, unit), fontproperties=_FP_SMALL, ha='center', va='top', color='blue')
    ax.text(ix - 0.4, iy + ih/2, _label(ih, unit), fontproperties=_FP_SMALL, ha='right', va='center', color='blue', rotation=90)

    margin = 1
    ax.set_xlim(-margin, ow + margin)
    ax.set_ylim(-margin, oh + margin)
    ax.set_aspect('equal')
    ax.axis('off')
    fig.tight_layout()
    fig.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close(fig)


def draw_square_with_border(params, output_path):
    """正方形外围加宽（边框型阴影面积题）"""
    side = params['inner_side']
    bw = params['border_w']
    unit = _unit(params)

    fig, ax = plt.subplots(1, 1, figsize=(3.5, 3.5))
    outer_side = side + bw * 2
    outer = patches.Rectangle((0, 0), outer_side, outer_side, linewidth=1.5, edgecolor='black', facecolor='lightyellow')
    ax.add_patch(outer)
    inner = patches.Rectangle((bw, bw), side, side, linewidth=1.5, edgecolor='black', facecolor='white', linestyle='--')
    ax.add_patch(inner)

    ax.text(bw + side/2, -0.4, _label(side, unit), fontproperties=_FP, ha='center', va='top')
    ax.text(bw/2, side + bw + 0.5, _label(bw, unit), fontproperties=_FP_SMALL, ha='center', va='bottom', color='blue')

    margin = 1
    ax.set_xlim(-margin, outer_side + margin)
    ax.set_ylim(-margin, outer_side + margin)
    ax.set_aspect('equal')
    ax.axis('off')
    fig.tight_layout()
    fig.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close(fig)


def draw_rect_with_border(params, output_path):
    """矩形外围加宽环形"""
    iw, ih = params['inner_w'], params['inner_h']
    bw = params['border_w']
    unit = _unit(params)

    fig, ax = plt.subplots(1, 1, figsize=(3.5, 3))
    ow, oh = iw + bw*2, ih + bw*2
    outer = patches.Rectangle((0, 0), ow, oh, linewidth=1.5, edgecolor='black', facecolor='lightyellow')
    ax.add_patch(outer)
    inner = patches.Rectangle((bw, bw), iw, ih, linewidth=1.5, edgecolor='black', facecolor='white', linestyle='--')
    ax.add_patch(inner)

    ax.text(bw + iw/2, -0.4, _label(iw, unit), fontproperties=_FP, ha='center', va='top')
    ax.text(-0.5, bw + ih/2, _label(ih, unit), fontproperties=_FP, ha='right', va='center', rotation=90)
    ax.text(bw/2, oh + 0.5, _label(bw, unit), fontproperties=_FP_SMALL, ha='center', va='bottom', color='blue')

    margin = 1
    ax.set_xlim(-margin, ow + margin)
    ax.set_ylim(-margin, oh + margin)
    ax.set_aspect('equal')
    ax.axis('off')
    fig.tight_layout()
    fig.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close(fig)


def draw_rect_wall(params, output_path):
    """一面靠墙围篱笆"""
    w, h = params['rect_w'], params['rect_h']
    wall = params.get('wall_side', 'bottom')
    unit = _unit(params)

    fig, ax = plt.subplots(1, 1, figsize=(3.5, 3))
    rect = patches.Rectangle((0, 0), w, h, linewidth=1.5, edgecolor='black', facecolor='lightyellow')
    ax.add_patch(rect)

    # 画墙（粗线+斜线填充）
    wall_style = dict(linewidth=4, color='brown')
    label_style = dict(fontproperties=_FP, ha='center', va='center', color='brown')
    if wall == 'bottom':
        ax.plot([0, w], [0, 0], **wall_style)
        ax.text(w/2, -0.5, '墙', **label_style)
    elif wall == 'top':
        ax.plot([0, w], [h, h], **wall_style)
        ax.text(w/2, h + 0.5, '墙', **label_style)
    elif wall == 'left':
        ax.plot([0, 0], [0, h], **wall_style)
        ax.text(-0.7, h/2, '墙', **label_style, rotation=90)
    elif wall == 'right':
        ax.plot([w, w], [0, h], **wall_style)
        ax.text(w + 0.7, h/2, '墙', **label_style, rotation=90)

    ax.text(w/2, h + 0.6, _label(w, unit), fontproperties=_FP, ha='center', va='bottom')
    ax.text(-0.7, h/2, _label(h, unit), fontproperties=_FP, ha='right', va='center', rotation=90)

    margin = 1.2
    ax.set_xlim(-margin, w + margin)
    ax.set_ylim(-margin, h + margin)
    ax.set_aspect('equal')
    ax.axis('off')
    fig.tight_layout()
    fig.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close(fig)


def draw_rect(params, output_path):
    """普通矩形标注尺寸"""
    w, h = params.get('width', params.get('side', 1)), params.get('height', params.get('side', 1))
    unit = _unit(params)

    fig, ax = plt.subplots(1, 1, figsize=(3.5, 2.5))
    rect = patches.Rectangle((0, 0), w, h, linewidth=1.5, edgecolor='black', facecolor='lightyellow')
    ax.add_patch(rect)

    ax.text(w/2, -0.4, _label(w, unit), fontproperties=_FP, ha='center', va='top')
    ax.text(-0.6, h/2, _label(h, unit), fontproperties=_FP, ha='right', va='center', rotation=90)

    margin = 1
    ax.set_xlim(-margin, w + margin)
    ax.set_ylim(-margin, h + margin)
    ax.set_aspect('equal')
    ax.axis('off')
    fig.tight_layout()
    fig.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close(fig)


def draw_grid_area(params, output_path):
    """方格纸上的不规则图形"""
    gw, gh = params['grid_w'], params['grid_h']
    cells = params['cells']

    fig, ax = plt.subplots(1, 1, figsize=(3, 3))
    for x in range(gw + 1):
        ax.plot([x, x], [0, gh], linewidth=0.5, color='gray')
    for y in range(gh + 1):
        ax.plot([0, gw], [y, y], linewidth=0.5, color='gray')
    for cx, cy in cells:
        rect = patches.Rectangle((cx, cy), 1, 1, linewidth=0.5, edgecolor='gray', facecolor='lightyellow')
        ax.add_patch(rect)

    ax.set_xlim(-0.2, gw + 0.2)
    ax.set_ylim(-0.2, gh + 0.2)
    ax.set_aspect('equal')
    ax.axis('off')
    fig.tight_layout()
    fig.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close(fig)


DRAWERS = {
    'rect_in_rect': draw_rect_in_rect,
    'square_with_border': draw_square_with_border,
    'rect_with_border': draw_rect_with_border,
    'rect_wall': draw_rect_wall,
    'rect': draw_rect,
    'square': draw_rect,
    'grid_area': draw_grid_area,
}


def generate_figure(figure_desc, output_path):
    """根据figure描述生成图片。figure_desc = {"type": "...", "params": {...}}"""
    fig_type = figure_desc['type']
    params = figure_desc.get('params', {})
    drawer = DRAWERS.get(fig_type)
    if drawer is None:
        raise ValueError(f"未知图形类型: {fig_type}")
    drawer(params, output_path)
    return output_path
