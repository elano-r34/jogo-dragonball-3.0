import pygame
from pygame.locals import *
from sys import exit
from random import randint
from math import sin, cos, pi, hypot

pygame.init()

try:
    pygame.mixer.quit()
    pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
    pygame.mixer.music.load("musicadgb.mp3")
    pygame.mixer.music.set_volume(0.3)
    pygame.mixer.music.play(-1)
    print("🎵 Música de fundo tocando com sucesso!")
except Exception as e:
    print(f"❌ Erro ao carregar música: {e}")

largura = 1920
altura = 1080
x = largura / 2
y = altura / 2

relogio = pygame.time.Clock()
esferas = []
tempo_ultima_esfera = 0
intervalo_esferas = 60

vidas = 3
game_over = False
tempo_invencivel = 0
duracao_invencivel = 60
pontos = 0

fonte = pygame.font.SysFont('arial', 60, True, True)
fonte_game_over = pygame.font.SysFont('arial', 120, True, True)
janela = pygame.display.set_mode((largura, altura))
pygame.display.set_caption("Jogo do Shenron 🐉 - Cuidado com as Esferas Malignas!")

tempo_animacao = 0
velocidade_animacao = 0.1
amplitude_ondulacao = 6

def desenhar_estrela(surface, cor, pos, tamanho):
    x, y = pos
    pontos = []
    for i in range(10):
        angulo = i * pi / 5
        raio = tamanho if i % 2 == 0 else tamanho / 2.5
        ponto_x = x + cos(angulo - pi/2) * raio
        ponto_y = y + sin(angulo - pi/2) * raio
        pontos.append((ponto_x, ponto_y))
    pygame.draw.polygon(surface, cor, pontos)

def desenhar_shenron_animado(surface, pos, tempo, invencivel=False):
    x, y = pos
    if invencivel and pygame.time.get_ticks() % 200 < 100:
        return
    verde = (0, 180, 0)
    vermelho = (220, 0, 0)
    dourado = (255, 200, 50)
    ondulacoes = []
    for i in range(8):
        ondulacao = sin(tempo * 2 + i * 0.4) * amplitude_ondulacao
        ondulacoes.append(ondulacao)
    comprimento_corpo = 300
    pontos_corpo_superior = []
    pontos_corpo_inferior = []
    for i in range(8):
        segmento_x = x + (i * (comprimento_corpo // 7))
        ponto_superior = (segmento_x, y + 25 + ondulacoes[i])
        ponto_inferior = (segmento_x, y + 60 + ondulacoes[i])
        pontos_corpo_superior.append(ponto_superior)
        pontos_corpo_inferior.append(ponto_inferior)
    pontos_corpo = pontos_corpo_superior + list(reversed(pontos_corpo_inferior))
    pygame.draw.polygon(surface, verde, pontos_corpo)
    inclinacao_cabeca = sin(tempo * 3) * 4
    cabeca_pontos = [
        (x - 40, y + 20 + inclinacao_cabeca),
        (x, y + 20 + ondulacoes[0]),
        (x, y + 70 + ondulacoes[0]),
        (x - 40, y + 70 - inclinacao_cabeca)
    ]
    pygame.draw.polygon(surface, verde, cabeca_pontos)
    movimento_chifres = sin(tempo * 4) * 3
    chifre_esquerdo = pygame.Rect(x - 45, y + 12 + movimento_chifres, 12, 20)
    chifre_direito = pygame.Rect(x - 45, y + 62 - movimento_chifres, 12, 20)
    pygame.draw.rect(surface, dourado, chifre_esquerdo)
    pygame.draw.rect(surface, dourado, chifre_direito)
    piscar_olhos = abs(sin(tempo * 5)) > 0.7
    if piscar_olhos:
        olho_esquerdo = pygame.Rect(x - 30, y + 30 + inclinacao_cabeca, 8, 8)
        olho_direito = pygame.Rect(x - 30, y + 52 - inclinacao_cabeca, 8, 8)
        pygame.draw.rect(surface, vermelho, olho_esquerdo)
        pygame.draw.rect(surface, vermelho, olho_direito)
    movimento_bigodes = sin(tempo * 6) * 2
    pygame.draw.line(surface, vermelho, (x - 12, y + 25 + movimento_bigodes), (x, y + 15 + movimento_bigodes), 3)
    pygame.draw.line(surface, vermelho, (x - 12, y + 65 - movimento_bigodes), (x, y + 75 - movimento_bigodes), 3)
    brilho_escamas = (sin(tempo * 8) + 1) * 50
    vermelho_brilhante = (min(220 + brilho_escamas, 255), 0, 0)
    for i in range(7):
        movimento_escama = sin(tempo * 7 + i) * 2
        escama_x = x + 25 + (i * (comprimento_corpo // 7))
        escama = pygame.Rect(escama_x, y + 30 + movimento_escama, 20, 10)
        pygame.draw.rect(surface, vermelho_brilhante, escama)
    movimento_cauda = sin(tempo * 2 + 2) * amplitude_ondulacao
    cauda = pygame.Rect(x + comprimento_corpo, y + 30 + movimento_cauda, 50, 20)
    pygame.draw.rect(surface, verde, cauda)
    detalhe_cauda = pygame.Rect(x + comprimento_corpo + 12, y + 35 + movimento_cauda, 25, 5)
    pygame.draw.rect(surface, vermelho, detalhe_cauda)

def spawnar_esfera():
    x_pos = randint(100, 1820)
    y_pos = randint(100, 980)
    tipo = "boa" if randint(1, 100) <= 70 else "maligna"
    esferas.append([x_pos, y_pos, tipo])

def desenhar_esfera(x_pos, y_pos, tipo):
    raio = 35
    if tipo == "boa":
        cor_esfera = (255, 140, 0)
        cor_estrela = (255, 0, 0)
        pygame.draw.circle(janela, cor_esfera, (x_pos, y_pos), raio)
        desenhar_estrela(janela, cor_estrela, (x_pos, y_pos), 15)
    else:
        cor_esfera = (139, 0, 0)
        cor_aura = (50, 50, 50)
        cor_estrela_maligna = (180, 0, 0)
        for i in range(3):
            pygame.draw.circle(janela, cor_aura, (x_pos, y_pos), raio + 5 + i*2)
        pygame.draw.circle(janela, cor_esfera, (x_pos, y_pos), raio)
        desenhar_estrela(janela, cor_estrela_maligna, (x_pos, y_pos), 15)

def mostrar_tela_game_over():
    janela.fill((0, 0, 0))
    texto_game_over = fonte_game_over.render("GAME OVER", True, (255, 0, 0))
    rect_game_over = texto_game_over.get_rect(center=(largura/2, altura/2 - 100))
    janela.blit(texto_game_over, rect_game_over)
    motivo = fonte.render("Shenron foi corrompido pela energia maligna!", True, (255, 255, 255))
    rect_motivo = motivo.get_rect(center=(largura/2, altura/2))
    janela.blit(motivo, rect_motivo)
    pontos_final = fonte.render(f"Pontuação Final: {pontos}", True, (255, 215, 0))
    rect_pontos = pontos_final.get_rect(center=(largura/2, altura/2 + 100))
    janela.blit(pontos_final, rect_pontos)
    reiniciar = fonte.render("Pressione R para jogar novamente", True, (200, 200, 200))
    rect_reiniciar = reiniciar.get_rect(center=(largura/2, altura/2 + 200))
    janela.blit(reiniciar, rect_reiniciar)
    pygame.display.update()

def reiniciar_jogo():
    global x, y, pontos, vidas, game_over, tempo_invencivel, esferas
    x = largura / 2
    y = altura / 2
    pontos = 0
    vidas = 3
    game_over = False
    tempo_invencivel = 0
    esferas = []
    print("🔄 Jogo reiniciado!")

spawnar_esfera()

while True:
    relogio.tick(60)
    janela.fill((0, 0, 0))
    tempo_animacao += velocidade_animacao
    if tempo_invencivel > 0:
        tempo_invencivel -= 1

    for event in pygame.event.get():
        if event.type == QUIT:
            pygame.quit()
            exit()
        elif event.type == KEYDOWN:
            if game_over and event.key == K_r:
                reiniciar_jogo()
            elif event.key == K_m:
                if pygame.mixer.music.get_busy():
                    pygame.mixer.music.pause()
                    print("🔇 Música pausada")
                else:
                    pygame.mixer.music.unpause()
                    print("🔊 Música retomada")
            elif event.key == K_PLUS or event.key == K_EQUALS:
                vol = pygame.mixer.music.get_volume()
                pygame.mixer.music.set_volume(min(1.0, vol + 0.1))
                print(f"🔊 Volume: {pygame.mixer.music.get_volume():.1f}")
            elif event.key == K_MINUS:
                vol = pygame.mixer.music.get_volume()
                pygame.mixer.music.set_volume(max(0.0, vol - 0.1))
                print(f"🔈 Volume: {pygame.mixer.music.get_volume():.1f}")

    if game_over:
        mostrar_tela_game_over()
        continue

    keys = pygame.key.get_pressed()
    if keys[K_LEFT]: x -= 5
    if keys[K_RIGHT]: x += 5
    if keys[K_UP]: y -= 5
    if keys[K_DOWN]: y += 5

    if x < -300: x = largura
    elif x > largura: x = -300
    if y < -60: y = altura
    elif y > altura: y = -60

    tempo_ultima_esfera += 1
    if tempo_ultima_esfera >= intervalo_esferas and len(esferas) < 10:
        spawnar_esfera()
        tempo_ultima_esfera = 0

    desenhar_shenron_animado(janela, (x, y), tempo_animacao, tempo_invencivel > 0)
    centro_shenron = (x - 20, y + 45)

    for esfera in esferas[:]:
        x_esf, y_esf, tipo = esfera
        desenhar_esfera(x_esf, y_esf, tipo)
        dist = hypot(centro_shenron[0] - x_esf, centro_shenron[1] - y_esf)
        if dist < 70:
            if tipo == "boa":
                pontos += 1
                print(f"⭐ Esfera boa coletada! Pontos: {pontos}")
            else:
                if tempo_invencivel <= 0:
                    vidas -= 1
                    tempo_invencivel = duracao_invencivel
                    print(f"💀 Esfera maligna! Vidas: {vidas}")
                    if vidas <= 0:
                        game_over = True
                        print("🎮 GAME OVER! Shenron foi corrompido!")
            esferas.remove(esfera)
            spawnar_esfera()

    mensagem_pontos = f'Pontos: {pontos}'
    texto_pontos = fonte.render(mensagem_pontos, True, (255, 255, 255))
    rect_pontos = texto_pontos.get_rect(center=(largura / 2, 60))
    janela.blit(texto_pontos, rect_pontos)

    mensagem_vidas = f'Vidas: {vidas}'
    texto_vidas = fonte.render(mensagem_vidas, True, (255, 50, 50))
    janela.blit(texto_vidas, (50, 50))

    mensagem_esferas = f'Esferas: {len(esferas)}'
    texto_esferas = fonte.render(mensagem_esferas, True, (200, 200, 200))
    janela.blit(texto_esferas, (largura - 250, 50))

    pygame.display.update()
