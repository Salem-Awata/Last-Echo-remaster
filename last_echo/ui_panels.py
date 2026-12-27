"""Steel Archive bitmap lettering, nine-slice frames and instrument icons."""
from functools import lru_cache
import pygame
from last_echo.viewport import pointer
from last_echo.assets_config import INK,GUN,SLATE,STEEL,FROST,SERVICE,RUST,ALARM

PANEL,BORDER,CYAN,TEXT,GOLD = GUN,STEEL,SERVICE,FROST,RUST
# Five columns, least significant bit at the top.
GLYPHS = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", """
7e1111117e 7f49494936 3e41414122 7f4141221c 7f49494941 7f09090901
3e4149497a 7f0808087f 00417f4100 2040413f01 7f08142241 7f40404040
7f020c027f 7f0408107f 3e4141413e 7f09090906 3e4151215e 7f09192946
2649494932 01017f0101 3f4040403f 1f2040201f 7f2018207f 6314081463
0708700807 6151494543 3e5149453e 00427f4000 4261514946 2141454b31
1814127f10 2745454539 3c4a494930 0171090503 3649494936 064949291e
""".split()))
GLYPHS.update(dict(zip(" +-/.:|%!?<>","0000000000 08083e0808 0808080808 2010080402 0060600000 0036360000 00007f0000 2313086462 00005f0000 0201510906 0814224100 0041221408".split())))


class PixelFont:
    def __init__(self,scale):
        self.scale=scale

    @lru_cache(384)
    def render(self,text,aa,color,bg=None):
        s=pygame.Surface((max(1,len(text)*6-1),7),pygame.SRCALPHA)
        if bg:
            s.fill(bg)
        for i,c in enumerate(text.upper()):
            for x,bits in enumerate(bytes.fromhex(GLYPHS.get(c,GLYPHS["?"]))):
                for y in range(7):
                    if bits>>y&1:
                        s.set_at((6*i+x,y),color)
        return pygame.transform.scale_by(s,self.scale)


@lru_cache(384)
def text_image(font,text,color):
    return font.render(text,False,color)


@lru_cache(48)
def frame(size):
    src=pygame.Surface((9,9))
    src.fill(INK)
    pygame.draw.rect(src,STEEL,(1,1,7,7))
    pygame.draw.rect(src,SLATE,(2,2,6,6))
    pygame.draw.rect(src,GUN,(2,2,5,5))
    pygame.draw.line(src,FROST,(1,1),(2,1))
    out=pygame.Surface(size)
    for i,(x,w) in enumerate(((0,3),(3,size[0]-6),(size[0]-3,3))):
        for j,(y,h) in enumerate(((0,3),(3,size[1]-6),(size[1]-3,3))):
            out.blit(pygame.transform.scale(src.subsurface(i*3,j*3,3,3),(w,h)),(x,y))
    return out


def panel(surface,rect):
    surface.blit(frame(rect.size),rect)


def button(surface,rect,label,font,selected=False):
    panel(surface,rect)
    if selected or rect.collidepoint(pointer()):
        pygame.draw.rect(surface,CYAN,rect,1)
    image=text_image(font,label,TEXT)
    surface.blit(image,image.get_rect(center=rect.center))


# Seven rows of icon pixels, expanded into a 16x16 tile.
ICONS = {
    "Edge":"03070e1c387040","Stride":"48241209482412","Reach":"081c2a08080808",
    "Sweep":"1c224100141c08","Rhythm":"00102a452a1000","Tempo":"1c22494d41221c",
    "Heart":"36497f7f3e1c08","Mend":"083e08001c221c","Toll":"1c22494949221c",
    "Fang":"41634163221408","Crush":"7c7c7810080402","Lunge":"041f3e7c381000",
    "Guard":"7f4949493e1c08","Reflex":"0e1c387e0e1c18","Cull":"41221408142241",
    "Refrain":"3c42031f03023c","Afterimage":"5028140a142850","Phoenix":"4122553e1c2a08",
    "Repair":"18187e7e181800","Overclock":"081c3e08081c3e"}


@lru_cache(64)
def icon(key,color):
    s=pygame.Surface((16,16),pygame.SRCALPHA)
    for y,row in enumerate(bytes.fromhex(ICONS[key])):
        for x in range(7):
            if row>>x&1:
                s.fill(color,(1+x*2,1+y*2,2,2))
    return s
