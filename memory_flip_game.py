import pygame
import random
import time
import math  # 使用 Python 标准库的 math 模块

# 初始化 Pygame
pygame.init()

# 游戏配置
WINDOW_SIZE = 500
WINDOW_CENTER = WINDOW_SIZE // 2
CARD_SIZE = 100
CARD_SPACING = 15
GRID_SIZE = 4
TOTAL_CARDS = GRID_SIZE * GRID_SIZE
PAIRS = TOTAL_CARDS // 2

# 颜色配置（科技蓝灰调深色背景）
BG_COLOR = (45, 55, 72)
CARD_BACK_COLOR = (93, 109, 126)
CARD_FRONT_COLOR = (149, 165, 166)
TEXT_COLOR = (236, 240, 241)
HIGHLIGHT_COLOR = (52, 152, 219)
MATCH_COLOR = (46, 204, 113)
WIN_COLOR = (241, 196, 15)

# 设置窗口
window = pygame.display.set_mode((WINDOW_SIZE, WINDOW_SIZE))
pygame.display.set_caption("记忆翻牌游戏")
clock = pygame.time.Clock()

# 字体设置 - 使用系统字体解决中文乱码问题
def get_chinese_font(size):
    try:
        # 尝试使用系统中文字体
        return pygame.font.SysFont('SimHei', size)  # Windows 系统字体
    except:
        try:
            return pygame.font.SysFont('Microsoft YaHei', size)
        except:
            # 如果没有找到中文字体，使用默认字体
            return pygame.font.Font(None, size)

font_small = get_chinese_font(24)
font_medium = get_chinese_font(36)
font_large = get_chinese_font(48)

# 卡片符号绘制函数
def draw_symbol(surface, symbol_type, x, y, size):
    center = (x + size // 2, y + size // 2)
    radius = size // 4

    if symbol_type == 0:  # 心形
        pygame.draw.polygon(surface, HIGHLIGHT_COLOR, [
            (center[0], center[1] - radius // 2),
            (center[0] - radius, center[1] + radius // 2),
            (center[0], center[1] + radius),
            (center[0] + radius, center[1] + radius // 2)
        ])
    elif symbol_type == 1:  # 星星
        points = []
        for i in range(5):
            angle = i * 4 * math.pi / 5 - math.pi / 2
            if i % 2 == 0:
                r = radius
            else:
                r = radius // 2
            points.append((center[0] + r * 1.2 * math.cos(angle),
                           center[1] + r * 1.2 * math.sin(angle)))
        pygame.draw.polygon(surface, HIGHLIGHT_COLOR, points)
    elif symbol_type == 2:  # 菱形
        pygame.draw.polygon(surface, HIGHLIGHT_COLOR, [
            (center[0], center[1] - radius),
            (center[0] + radius, center[1]),
            (center[0], center[1] + radius),
            (center[0] - radius, center[1])
        ])
    elif symbol_type == 3:  # 圆
        pygame.draw.circle(surface, HIGHLIGHT_COLOR, center, radius)
    elif symbol_type == 4:  # 三角
        pygame.draw.polygon(surface, HIGHLIGHT_COLOR, [
            (center[0], center[1] - radius),
            (center[0] + radius, center[1] + radius // 2),
            (center[0] - radius, center[1] + radius // 2)
        ])
    elif symbol_type == 5:  # 正方
        pygame.draw.rect(surface, HIGHLIGHT_COLOR,
                         (center[0] - radius, center[1] - radius,
                          radius * 2, radius * 2))
    elif symbol_type == 6:  # 叉
        pygame.draw.line(surface, HIGHLIGHT_COLOR,
                         (center[0] - radius, center[1] - radius),
                         (center[0] + radius, center[1] + radius), 4)
        pygame.draw.line(surface, HIGHLIGHT_COLOR,
                         (center[0] + radius, center[1] - radius),
                         (center[0] - radius, center[1] + radius), 4)
    elif symbol_type == 7:  # 笑脸
        pygame.draw.circle(surface, HIGHLIGHT_COLOR, center, radius)
        pygame.draw.circle(surface, BG_COLOR,
                           (center[0] - radius // 3, center[1] - radius // 4),
                           radius // 6)
        pygame.draw.circle(surface, BG_COLOR,
                           (center[0] + radius // 3, center[1] - radius // 4),
                           radius // 6)
        pygame.draw.arc(surface, BG_COLOR,
                        (center[0] - radius // 2, center[1],
                         radius, radius // 2), 0, 3.1416, 2)

# 游戏初始化函数
def init_game():
    # 创建卡片列表：符号类型 + 状态（0: 未翻, 1: 已翻, 2: 已匹配）
    symbols = list(range(PAIRS)) * 2
    random.shuffle(symbols)

    cards = []
    grid_offset_x = (WINDOW_SIZE - (GRID_SIZE * CARD_SIZE + (GRID_SIZE - 1) * CARD_SPACING)) // 2
    grid_offset_y = (WINDOW_SIZE - (GRID_SIZE * CARD_SIZE + (GRID_SIZE - 1) * CARD_SPACING)) // 2 + 100

    for i in range(GRID_SIZE):
        for j in range(GRID_SIZE):
            x = grid_offset_x + j * (CARD_SIZE + CARD_SPACING)
            y = grid_offset_y + i * (CARD_SIZE + CARD_SPACING)
            card = {
                'symbol': symbols[i * GRID_SIZE + j],
                'x': x,
                'y': y,
                'state': 0,  # 0: 未翻, 1: 已翻, 2: 已匹配
                'alpha': 255,  # 透明度，用于消失动画
                'scale': 1.0  # 缩放，用于翻转动画
            }
            cards.append(card)

    return {
        'cards': cards,
        'flipped_cards': [],
        'matches': 0,
        'clicks': 0,
        'start_time': time.time(),
        'best_score': float('inf'),
        'game_over': False,
        'show_win': False,
        'flip_animation': [],
        'match_animation': []
    }

# 主游戏循环
def main():
    game_state = init_game()

    running = True
    while running:
        clock.tick(60)
        current_time = time.time()

        # 事件处理
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # 左键点击
                    if game_state['show_win']:
                        # 在胜利界面点击任意位置重玩
                        game_state = init_game()
                    else:
                        # 游戏进行中，处理卡片点击
                        mouse_x, mouse_y = pygame.mouse.get_pos()

                        # 检查是否点击重玩按钮
                        reset_text = font_small.render("按 R 键或点击重玩", True, TEXT_COLOR)
                        reset_rect = reset_text.get_rect(center=(WINDOW_CENTER, 30))
                        if reset_rect.collidepoint(mouse_x, mouse_y):
                            game_state = init_game()

                        # 处理卡片点击
                        for card in game_state['cards']:
                            if card['state'] == 0:  # 只点击未翻的牌
                                card_rect = pygame.Rect(card['x'], card['y'], CARD_SIZE, CARD_SIZE)
                                if card_rect.collidepoint(mouse_x, mouse_y):
                                    game_state['clicks'] += 1
                                    card['state'] = 1
                                    card['scale'] = 0.8  # 翻转动画开始
                                    game_state['flip_animation'].append(card)
                                    game_state['flipped_cards'].append(card)

                                    # 检查是否有两张牌翻开
                                    if len(game_state['flipped_cards']) == 2:
                                        # 检查匹配
                                        card1, card2 = game_state['flipped_cards']
                                        if card1['symbol'] == card2['symbol']:
                                            # 匹配成功
                                            game_state['matches'] += 1
                                            card1['state'] = 2
                                            card2['state'] = 2
                                            game_state['match_animation'].extend([card1, card2])
                                            game_state['flipped_cards'] = []

                                            # 检查游戏胜利
                                            if game_state['matches'] == PAIRS:
                                                game_state['game_over'] = True
                                                game_state['show_win'] = True
                                                # 更新最佳记录
                                                total_time = current_time - game_state['start_time']
                                                if total_time < game_state['best_score']:
                                                    game_state['best_score'] = total_time
                                        else:
                                            # 不匹配，延迟翻回
                                            pygame.time.set_timer(pygame.USEREVENT, 2000)

                                    break  # 一次只翻一张牌
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:  # R 键重玩
                    game_state = init_game()
            elif event.type == pygame.USEREVENT:
                # 翻回不匹配的牌
                pygame.time.set_timer(pygame.USEREVENT, 0)  # 取消定时器
                for card in game_state['flipped_cards']:
                    card['state'] = 0
                    card['scale'] = 0.8  # 翻转动画开始
                    game_state['flip_animation'].append(card)
                game_state['flipped_cards'] = []

        # 更新动画
        # 翻转动画
        for card in game_state['flip_animation']:
            if card['scale'] < 1.2:
                card['scale'] += 0.1
            else:
                card['scale'] = 1.0
                game_state['flip_animation'].remove(card)

        # 匹配消失动画
        for card in game_state['match_animation']:
            if card['alpha'] > 0:
                card['alpha'] -= 5
            else:
                card['alpha'] = 0
                game_state['match_animation'].remove(card)

        # 绘制背景
        window.fill(BG_COLOR)

        # 绘制 UI
        # 点击次数
        clicks_text = font_small.render(f"点击次数: {game_state['clicks']}", True, TEXT_COLOR)
        window.blit(clicks_text, (15, 15))

        # 用时
        if not game_state['game_over']:
            elapsed_time = int(current_time - game_state['start_time'])
        else:
            elapsed_time = int(game_state['best_score'] if game_state['show_win'] else current_time - game_state['start_time'])
        time_text = font_small.render(f"用时: {elapsed_time}秒", True, TEXT_COLOR)
        window.blit(time_text, (15, 40))

        # 最佳记录
        if game_state['best_score'] != float('inf'):
            best_text = font_small.render(f"最佳: {int(game_state['best_score'])}秒", True, TEXT_COLOR)
            window.blit(best_text, (15, 65))

        # 重玩提示
        reset_text = font_small.render("按 R 键或点击重玩", True, TEXT_COLOR)
        reset_rect = reset_text.get_rect(center=(WINDOW_CENTER, 90))
        window.blit(reset_text, reset_rect)

        # 绘制卡片
        for card in game_state['cards']:
            if card['alpha'] == 0:
                continue  # 完全消失的卡片不绘制

            # 保存当前绘图状态
            original_surface = window.copy()

            # 绘制卡片基础
            card_surface = pygame.Surface((CARD_SIZE, CARD_SIZE), pygame.SRCALPHA)
            card_surface.set_alpha(card['alpha'])

            if card['state'] == 0:  # 背面
                pygame.draw.rect(card_surface, CARD_BACK_COLOR,
                                 (0, 0, CARD_SIZE, CARD_SIZE), border_radius=10)
                # 背面图案（简单的几何图形）
                pygame.draw.circle(card_surface, HIGHLIGHT_COLOR,
                                   (CARD_SIZE // 2, CARD_SIZE // 2), 20, 3)
                pygame.draw.rect(card_surface, HIGHLIGHT_COLOR,
                                 (CARD_SIZE // 2 - 15, CARD_SIZE // 2 - 15, 30, 30), 3)
            else:  # 正面或已匹配
                pygame.draw.rect(card_surface, CARD_FRONT_COLOR,
                                 (0, 0, CARD_SIZE, CARD_SIZE), border_radius=10)
                # 绘制符号
                draw_symbol(card_surface, card['symbol'], 10, 10, CARD_SIZE - 20)

            # 应用缩放动画
            scaled_size = (int(CARD_SIZE * card['scale']), int(CARD_SIZE * card['scale']))
            scaled_card = pygame.transform.scale(card_surface, scaled_size)
            scaled_pos = (card['x'] + (CARD_SIZE - scaled_size[0]) // 2,
                          card['y'] + (CARD_SIZE - scaled_size[1]) // 2)

            # 绘制卡片
            window.blit(scaled_card, scaled_pos)

        # 绘制胜利界面
        if game_state['show_win']:
            # 半透明覆盖层
            overlay = pygame.Surface((WINDOW_SIZE, WINDOW_SIZE), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 128))
            window.blit(overlay, (0, 0))

            # 胜利文字
            win_text = font_large.render("通关！", True, WIN_COLOR)
            win_rect = win_text.get_rect(center=(WINDOW_CENTER, WINDOW_CENTER - 80))
            window.blit(win_text, win_rect)

            # 统计信息
            stats_text1 = font_medium.render(f"总点击: {game_state['clicks']}", True, TEXT_COLOR)
            stats_rect1 = stats_text1.get_rect(center=(WINDOW_CENTER, WINDOW_CENTER - 20))
            window.blit(stats_text1, stats_rect1)

            stats_text2 = font_medium.render(f"总用时: {elapsed_time}秒", True, TEXT_COLOR)
            stats_rect2 = stats_text2.get_rect(center=(WINDOW_CENTER, WINDOW_CENTER + 20))
            window.blit(stats_text2, stats_rect2)

            # 重玩提示
            play_again_text = font_medium.render("点击任意位置重玩", True, TEXT_COLOR)
            play_again_rect = play_again_text.get_rect(center=(WINDOW_CENTER, WINDOW_CENTER + 80))
            window.blit(play_again_text, play_again_rect)

        # 更新显示
        pygame.display.flip()

    # 退出游戏
    pygame.quit()

# 程序入口
if __name__ == "__main__":
    main()