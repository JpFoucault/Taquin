import sys
import numpy as np
import pygame

IMAGE       = "spongebob_meme_64.png"
TAILLE_CASE = 150
ESPACE      = 4
MARGE       = 20


def creer_grille(n):
    return np.arange(n * n, dtype=int).reshape(n, n)


def trouver_case_vide(grille):
    pos = np.argwhere(grille == 0)
    return int(pos[0, 0]), int(pos[0, 1])


def deplacer_tuile(grille, ligne, col):
    ligne_vide, col_vide = trouver_case_vide(grille)
    distance = abs(ligne_vide - ligne) + abs(col_vide - col)
    if distance == 1:
        tmp = grille[ligne_vide, col_vide]
        grille[ligne_vide, col_vide] = grille[ligne, col]
        grille[ligne, col] = tmp


def melanger_grille(grille):
    tmp = grille.shape[0]
    rng = np.random.default_rng()
    for i in range(500):
        ligne_vide, col_vide = trouver_case_vide(grille)
        voisins = []
        for deplacement_ligne, deplacement_col in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nouvelle_ligne = ligne_vide + deplacement_ligne
            nouvelle_col   = col_vide  + deplacement_col
            if 0 <= nouvelle_ligne < tmp and 0 <= nouvelle_col < tmp:
                voisins.append((nouvelle_ligne, nouvelle_col))
        choix = voisins[rng.integers(len(voisins))]
        deplacer_tuile(grille, *choix)


def redimensionner_image(image, nouvelle_taille):
    return pygame.transform.smoothscale(image, (nouvelle_taille, nouvelle_taille))


def image_en_pixels(image):
    tableau = pygame.surfarray.array3d(image)
    return np.transpose(tableau, (1, 0, 2))


def extraire_morceau(tableau_pixels, ligne, col):
    debut_ligne = ligne * TAILLE_CASE
    fin_ligne   = debut_ligne + TAILLE_CASE
    debut_col   = col * TAILLE_CASE
    fin_col     = debut_col + TAILLE_CASE
    return tableau_pixels[debut_ligne:fin_ligne, debut_col:fin_col, :]


def pixels_en_surface(morceau):
    morceau_oriente = np.transpose(morceau, (1, 0, 2)).copy()
    return pygame.surfarray.make_surface(morceau_oriente)


def decouper_image_en_tuiles(image, n):
    taille_totale = n * TAILLE_CASE
    image_redim   = redimensionner_image(image, taille_totale)
    pixels        = image_en_pixels(image_redim)
    tuiles = {}
    for ligne in range(n):
        for col in range(n):
            numero = ligne * n + col
            if numero == 0:
                continue
            morceau = extraire_morceau(pixels, ligne, col)
            tuiles[numero] = pixels_en_surface(morceau)
    return tuiles


def grille_est_resolue(grille):
    tmp = grille.shape[0]
    grille_solution = np.arange(tmp * tmp).reshape(tmp, tmp)
    return np.array_equal(grille, grille_solution)


def afficher_ecran_victoire(ecran, image, taille_fenetre):
    image_complete = redimensionner_image(image, taille_fenetre)
    ecran.blit(image_complete, (0, 0))
    police   = pygame.font.SysFont("segoeui", 48, bold=True)
    texte    = police.render("Vous avez gagne !", True, (255, 255, 255))
    position = texte.get_rect(center=(taille_fenetre // 2, taille_fenetre // 2))
    fond = pygame.Surface((position.width + 40, position.height + 20), pygame.SRCALPHA)
    fond.fill((0, 0, 0, 160))
    ecran.blit(fond, fond.get_rect(center=position.center))
    ecran.blit(texte, position)


def dessiner_grille(ecran, grille, tuiles):
    n = grille.shape[0]
    for ligne in range(n):
        for col in range(n):
            numero = int(grille[ligne, col])
            x = MARGE + col   * (TAILLE_CASE + ESPACE)
            y = MARGE + ligne * (TAILLE_CASE + ESPACE)
            zone = pygame.Rect(x, y, TAILLE_CASE, TAILLE_CASE)
            if numero == 0:
                pygame.draw.rect(ecran, (20, 20, 30), zone)
            else:
                ecran.blit(tuiles[numero], zone)


def lancer_jeu(n):
    pygame.init()
    taille_fenetre = n * TAILLE_CASE + (n - 1) * ESPACE + 2 * MARGE
    ecran   = pygame.display.set_mode((taille_fenetre, taille_fenetre))
    horloge = pygame.time.Clock()
    try:
        image = pygame.image.load(IMAGE).convert()
    except pygame.error:
        sys.exit(1)
    tuiles   = decouper_image_en_tuiles(image, n)
    grille   = creer_grille(n)
    melanger_grille(grille)
    victoire = False
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if not victoire:
                if event.type == pygame.KEYDOWN:
                    ligne_vide, col_vide = trouver_case_vide(grille)
                    if event.key == pygame.K_UP    and ligne_vide < n - 1: deplacer_tuile(grille, ligne_vide + 1, col_vide)
                    if event.key == pygame.K_DOWN  and ligne_vide > 0:     deplacer_tuile(grille, ligne_vide - 1, col_vide)
                    if event.key == pygame.K_LEFT  and col_vide  < n - 1:  deplacer_tuile(grille, ligne_vide, col_vide + 1)
                    if event.key == pygame.K_RIGHT and col_vide  > 0:      deplacer_tuile(grille, ligne_vide, col_vide - 1)
                    if event.key == pygame.K_r:
                        melanger_grille(grille)
        if not victoire and grille_est_resolue(grille):
            victoire = True
        ecran.fill((30, 30, 40))
        if victoire:
            afficher_ecran_victoire(ecran, image, taille_fenetre)
        else:
            dessiner_grille(ecran, grille, tuiles)
        pygame.display.flip()
        horloge.tick(30)


n = int(input("quel taille dois faire le taquin ?"))
lancer_jeu(n)