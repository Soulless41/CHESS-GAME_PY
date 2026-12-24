import pygame
import chess

# --- PROFESYONEL AYARLAR ---
KARE_BOYUTU = 65
PANEL_GENISLIK = 220
TAHTA_BOYUTU = 8 * KARE_BOYUTU
NORMAL_GENISLIK = TAHTA_BOYUTU + PANEL_GENISLIK
NORMAL_YUKSEKLIK = TAHTA_BOYUTU

# Renk Paleti (Modern Satranç Arayüzü)
BEYAZ_KARE = (238, 238, 210)
YESIL_KARE = (118, 150, 86)
SECILI_KARE = (186, 202, 68)      # Sarımsı yeşil
SON_HAMLE_RENGI = (246, 246, 105, 150) # Şeffaf sarı
HEDEF_NOKTA = (0, 0, 0, 50)       # Boş kareler için hafif gölge
YEME_NOKTASI = (255, 0, 0, 100)   # Taş yeme durumu için kırmızı halka

TAS_HARFLERI = {
    chess.PAWN: "P", chess.KNIGHT: "A", chess.BISHOP: "F",
    chess.ROOK: "K", chess.QUEEN: "V", chess.KING: "Ş"
}

def main():
    pygame.init()
    ekran = pygame.display.set_mode((NORMAL_GENISLIK, NORMAL_YUKSEKLIK))
    pygame.display.set_caption("Chess Pro - F: Tam Ekran | ESC: Çıkış")
    
    # Fontlar
    font_tas = pygame.font.SysFont("Segoe UI", 36, bold=True)
    font_panel = pygame.font.SysFont("Verdana", 16, bold=True)
    font_büyük = pygame.font.SysFont("Impact", 50)
    
    tahta = chess.Board()
    secili_kare = None
    yasal_hedefler = [] 
    yenen_taslar = []
    hamle_sayisi = 0
    tam_ekran = False

    running = True
    while running:
        w, h = ekran.get_size()
        ox, oy = (w - NORMAL_GENISLIK) // 2, (h - NORMAL_YUKSEKLIK) // 2
        ekran.fill((34, 34, 34))

        # 1. TAHTAYI VE ÖZEL EFEKTLERİ ÇİZ
        for r in range(8):
            for c in range(8):
                kare_id = chess.square(c, 7 - r)
                
                # Kare taban rengi
                renk = BEYAZ_KARE if (r + c) % 2 == 0 else YESIL_KARE
                pygame.draw.rect(ekran, renk, (ox + c*KARE_BOYUTU, oy + r*KARE_BOYUTU, KARE_BOYUTU, KARE_BOYUTU))
                
                # Son hamle vurgusu
                if tahta.move_stack and (kare_id == tahta.peek().to_square or kare_id == tahta.peek().from_square):
                    s = pygame.Surface((KARE_BOYUTU, KARE_BOYUTU), pygame.SRCALPHA)
                    s.fill((255, 255, 0, 80))
                    ekran.blit(s, (ox + c*KARE_BOYUTU, oy + r*KARE_BOYUTU))

                # Seçili kare vurgusu
                if kare_id == secili_kare:
                    pygame.draw.rect(ekran, SECILI_KARE, (ox + c*KARE_BOYUTU, oy + r*KARE_BOYUTU, KARE_BOYUTU, KARE_BOYUTU))

                # Şah çekilme durumu
                if tahta.is_check() and tahta.piece_at(kare_id) and tahta.piece_at(kare_id).piece_type == chess.KING and tahta.piece_at(kare_id).color == tahta.turn:
                    pygame.draw.rect(ekran, (255, 0, 0), (ox + c*KARE_BOYUTU, oy + r*KARE_BOYUTU, KARE_BOYUTU, KARE_BOYUTU), 4)

                # Taşlar
                p = tahta.piece_at(kare_id)
                if p:
                    txt_color = (255, 255, 255) if p.color == chess.WHITE else (10, 10, 10)
                    outline = (0, 0, 0) if p.color == chess.WHITE else (200, 200, 200)
                    
                    # Gölgeli yazı (depth etkisi)
                    char = TAS_HARFLERI[p.piece_type]
                    t_surf = font_tas.render(char, True, txt_color)
                    o_surf = font_tas.render(char, True, outline)
                    
                    x = ox + c*KARE_BOYUTU + (KARE_BOYUTU - t_surf.get_width()) // 2
                    y = oy + r*KARE_BOYUTU + (KARE_BOYUTU - t_surf.get_height()) // 2
                    ekran.blit(o_surf, (x+2, y+2))
                    ekran.blit(t_surf, (x, y))

        # 2. HAMLE YARDIMCISI (Üst katman)
        for h_kare in yasal_hedefler:
            c, r = chess.square_file(h_kare), 7 - chess.square_rank(h_kare)
            merkez = (ox + c*KARE_BOYUTU + KARE_BOYUTU//2, oy + r*KARE_BOYUTU + KARE_BOYUTU//2)
            if tahta.piece_at(h_kare):
                pygame.draw.circle(ekran, (255, 0, 0), merkez, KARE_BOYUTU//2 - 5, 3) # Yeme halkası
            else:
                s = pygame.Surface((KARE_BOYUTU, KARE_BOYUTU), pygame.SRCALPHA)
                pygame.draw.circle(s, (0, 0, 0, 40), (KARE_BOYUTU//2, KARE_BOYUTU//2), 10)
                ekran.blit(s, (ox + c*KARE_BOYUTU, oy + r*KARE_BOYUTU))

        # 3. PROFESYONEL PANEL
        pygame.draw.rect(ekran, (45, 45, 48), (ox + TAHTA_BOYUTU, oy, PANEL_GENISLIK, TAHTA_BOYUTU))
        
        # Üst Bilgi
        pygame.draw.line(ekran, (100, 100, 100), (ox+TAHTA_BOYUTU+10, oy+45), (ox+TAHTA_BOYUTU+PANEL_GENISLIK-10, oy+45))
        sira_str = "BEYAZIN SIRASI" if tahta.turn == chess.WHITE else "SİYAHIN SIRASI"
        s_txt = font_panel.render(sira_str, True, (255, 255, 255) if tahta.turn == chess.WHITE else (180, 180, 180))
        ekran.blit(s_txt, (ox + TAHTA_BOYUTU + 20, oy + 15))

        # Sayaç Kutusu
        pygame.draw.rect(ekran, (20, 20, 20), (ox+TAHTA_BOYUTU+20, oy+60, 180, 50), border_radius=8)
        c_txt = font_panel.render(f"TOPLAM HAMLE: {hamle_sayisi}", True, (0, 255, 150))
        ekran.blit(c_txt, (ox + TAHTA_BOYUTU + 35, oy + 75))

        # Yenen Taşlar Bölümü
        y_txt = font_panel.render("ESİR ALINANLAR", True, (130, 130, 130))
        ekran.blit(y_txt, (ox + TAHTA_BOYUTU + 20, oy + 130))
        for i, (char, color) in enumerate(yenen_taslar):
            c_val = (255, 255, 255) if color == chess.WHITE else (90, 90, 90)
            p_txt = font_panel.render(char, True, c_val)
            ekran.blit(p_txt, (ox+TAHTA_BOYUTU+25+(i%5)*35, oy+160+(i//5)*35))

        # 4. OYUN SONU EKRANI (Overlay)
        if tahta.is_game_over():
            overlay = pygame.Surface((TAHTA_BOYUTU, TAHTA_BOYUTU), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            ekran.blit(overlay, (ox, oy))
            res_txt = "MAT!" if tahta.is_checkmate() else "BERABERE!"
            msg = font_büyük.render(res_txt, True, (255, 255, 255))
            ekran.blit(msg, (ox + TAHTA_BOYUTU//2 - msg.get_width()//2, oy + TAHTA_BOYUTU//2 - 40))

        # 5. OLAY YÖNETİMİ
        for event in pygame.event.get():
            if event.type == pygame.QUIT: running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE: running = False
                if event.key == pygame.K_f:
                    tam_ekran = not tam_ekran
                    ekran = pygame.display.set_mode((0,0), pygame.FULLSCREEN) if tam_ekran else pygame.display.set_mode((NORMAL_GENISLIK, NORMAL_YUKSEKLIK))

            if event.type == pygame.MOUSEBUTTONDOWN and not tahta.is_game_over():
                pos = pygame.mouse.get_pos()
                col, row = (pos[0]-ox)//KARE_BOYUTU, 7-((pos[1]-oy)//KARE_BOYUTU)
                
                if 0 <= col < 8 and 0 <= row < 8:
                    k = chess.square(col, row)
                    if secili_kare is not None and k in yasal_hedefler:
                        target = tahta.piece_at(k)
                        if target: yenen_taslar.append((TAS_HARFLERI[target.piece_type], target.color))
                        move = chess.Move(secili_kare, k)
                        if tahta.piece_at(secili_kare).piece_type == chess.PAWN and (row == 0 or row == 7): move.promotion = chess.QUEEN
                        tahta.push(move)
                        hamle_sayisi += 1
                        secili_kare, yasal_hedefler = None, []
                    else:
                        p = tahta.piece_at(k)
                        if p and p.color == tahta.turn:
                            secili_kare = k
                            yasal_hedefler = [h.to_square for h in tahta.legal_moves if h.from_square == k]
                        else:
                            secili_kare, yasal_hedefler = None, []

        pygame.display.flip()
    pygame.quit()

if __name__ == "__main__":
    main()
