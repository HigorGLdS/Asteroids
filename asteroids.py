import pygame
import math
import random
import sys

# === CONFIGURAÇÕES ===
LARGURA, ALTURA = 800, 600
FPS = 60


# === CORES ===
PRETO = (0, 0, 0)
BRANCO = (255, 255, 255)
CINZA = (100, 100, 100)


# === INICIALIZAÇÃO ===
pygame.init()
pygame.mixer.init()
tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("🚀 Asteroids")
relogio = pygame.time.Clock()
fonte = pygame.font.SysFont("consolas", 25)

# === SONS ===
try:
    som_tiro = pygame.mixer.Sound("sons/tiro.wav")
    som_explosao = pygame.mixer.Sound("sons/explosao.wav")
    pygame.mixer.music.load("sons/trilha.mp3")
    pygame.mixer.music.play(-1)
except:
    print("⚠️ Sons não encontrados - o jogo continuará sem áudio.")

# === CLASSES ===


class Nave:
    def __init__(self):
        self.x = LARGURA / 2
        self.y = ALTURA / 2
        self.vel = 0
        self.angulo = 0
        self.tamanho = 20
        self.cor = BRANCO
        self.vida = True

    def desenhar(self):
        # Calcula a forma triangular da nave
        ponto_frente = (self.x + math.cos(math.radians(self.angulo)) * self.tamanho, self.y - math.sin(math.radians(self.angulo)) * self.tamanho)
        ponto_esq = (self.x + math.cos(math.radians(self.angulo + 140)) * self.tamanho * 0.7, self.y - math.sin(math.radians(self.angulo + 140)) * self.tamanho * 0.7)
        ponto_dir = (self.x + math.cos(math.radians(self.angulo - 140)) * self.tamanho * 0.7, self.y - math.sin(math.radians(self.angulo - 140)) * self.tamanho * 0.7)
        pygame.draw.polygon(tela, self.cor, [ponto_frente, ponto_esq, ponto_dir], 2)

    def mover(self):
        self.x += math.cos(math.radians(self.angulo)) * self.vel
        self.y -= math.sin(math.radians(self.angulo)) * self.vel

        # Teletransporte nas bordas
        if self.x > LARGURA: self.x = 0
        elif self.x < 0: self.x = LARGURA
        if self.y > ALTURA: self.y = 0
        elif self.y < 0: self.y = ALTURA

    def acelerar(self):
        self.vel = min(self.vel + 0.1, 6)

    def desacelerar(self):
        self.vel = max(self.vel - 0.1, 0)


class Tiro:
    def __init__(self, x, y, angulo):
        self.x = x
        self.y = y
        self.angulo = angulo
        self.vel = 10
        self.vivo = True

    def mover(self):
        self.x += math.cos(math.radians(self.angulo)) * self.vel
        self.y -= math.sin(math.radians(self.angulo)) * self.vel
        if self.x < 0 or self.x > LARGURA or self.y < 0 or self.y > ALTURA:
            self.vivo = False

    def desenhar(self):
        pygame.draw.circle(tela, BRANCO, (int(self.x), int(self.y)), 3)


class Asteroide:
    def __init__(self):
        self.x = random.choice([0, LARGURA])
        self.y = random.randint(0, ALTURA)
        self.velx = random.uniform(-2, 2)
        self.vely = random.uniform(-2, 2)
        self.tamanho = random.randint(20, 50)
        self.vivo = True

    def mover(self):
        self.x += self.velx
        self.y += self.vely

        if self.x > LARGURA: self.x = 0
        elif self.x < 0: self.x = LARGURA
        if self.y > ALTURA: self.y = 0
        elif self.y < 0: self.y = ALTURA

    def desenhar(self):
        pygame.draw.circle(tela, CINZA, (int(self.x), int(self.y)), self.tamanho, 2)


def main():
    nave = Nave()
    tiros = []
    asteroides = [Asteroide() for _ in range(6)]
    pontos = 0
    rodando = True

    while rodando:
        relogio.tick(FPS)
        tela.fill(PRETO)

        # --- EVENTOS ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if som_tiro: som_tiro.play()
                    tiros.append(Tiro(nave.x, nave.y, nave.angulo))

        # --- CONTROLES ---
        teclas = pygame.key.get_pressed()
        if teclas[pygame.K_UP]:
            nave.acelerar()
        if teclas[pygame.K_DOWN]:
            nave.desacelerar()
        if teclas[pygame.K_LEFT]:
            nave.angulo += 5
        if teclas[pygame.K_RIGHT]:
            nave.angulo -= 5

        # --- MOVIMENTOS ---
        nave.mover()
        for tiro in tiros: tiro.mover()
        for ast in asteroides: ast.mover()

        # --- COLISÕES ---
        for ast in asteroides:
            for tiro in tiros:
                if math.hypot(ast.x - tiro.x, ast.y - tiro.y) < ast.tamanho:
                    if som_explosao: som_explosao.play()
                    ast.vivo = False
                    tiro.vivo = False
                    pontos += 10

            if math.hypot(ast.x - nave.x, ast.y - nave.y) < ast.tamanho:
                if som_explosao: som_explosao.play()
                nave.vida = False

        tiros = [t for t in tiros if t.vivo]
        asteroides = [a for a in asteroides if a.vivo]

        # Respawn
        if len(asteroides) < 6:
            asteroides.append(Asteroide())

        # --- DESENHO ---
        nave.desenhar()
        for tiro in tiros: tiro.desenhar()
        for ast in asteroides: ast.desenhar()

        pontos_txt = fonte.render(f"Pontos: {pontos}", True, BRANCO)
        tela.blit(pontos_txt, (10, 10))

        if not nave.vida:
            mostrar_game_over(pontos)
            rodando = False

        pygame.display.flip()


def mostrar_game_over(pontos):
    tela.fill(PRETO)
    texto1 = fonte.render("💀 GAME OVER 💀", True, BRANCO)
    texto2 = fonte.render(f"Pontos: {pontos}", True, BRANCO)
    texto3 = fonte.render("pressione R para reiniciar ou ESC para sair", True, CINZA)
    tela.blit(texto1, (LARGURA // 2 - 120, ALTURA // 2 - 60))
    tela.blit(texto2, (LARGURA // 2 - 80, ALTURA // 2))
    tela.blit(texto3, (LARGURA // 2 - 250, ALTURA // 2 + 60))
    pygame.display.flip()

    esperando = True
    while esperando:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    main()
                    esperando = False
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()


if __name__ == "__main__":
    main()
