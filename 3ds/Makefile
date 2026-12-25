# Angel and The Life Broken — version 3DS. À lancer avec devkitARM (image Docker devkitpro/devkitarm) : make -C 3ds
include $(DEVKITARM)/3ds_rules
NOM     := AngelAndTheLifeBroken
B       := build
JEU     := $(filter-out ../source/graphismes.c ../source/fichiers.c ../source/sauvegarde.c ../source/console.c,$(wildcard ../source/*.c)) $(wildcard ../source/gen/*.c)
C       := $(JEU) $(wildcard source/*.c) $(wildcard source/gen/*.c)
O       := $(addprefix $(B)/,$(notdir $(C:.c=.o))) $(B)/monde_shbin.o
VPATH   := ../source ../source/gen source source/gen
ARCH    := -march=armv6k -mtune=mpcore -mfloat-abi=hard -mtp=soft
CFLAGS  := -g -O2 -Wall -Wno-unused-function -Wno-format-truncation -mword-relocations -ffunction-sections -fdata-sections $(ARCH) -D__3DS__ -Iinclude -Isource -I$(B) -I../source -isystem $(CTRULIB)/include -isystem $(DEVKITPRO)/portlibs/3ds/include $(ESSAI) -MMD -MP
LDFLAGS := -specs=3dsx.specs -g $(ARCH) -Wl,--gc-sections -Wl,-Map,$(B)/$(NOM).map
all: $(NOM).3dsx
$(B)/%.o: %.c | $(B)/monde_shbin.h
	@echo $(notdir $<); $(CC) $(CFLAGS) -c $< -o $@
$(B)/monde_shbin.h $(B)/monde_shbin.o: source/monde.v.pica
	@mkdir -p $(B); picasso -o $(B)/monde.shbin $<; cd $(B) && bin2s -H monde_shbin.h monde.shbin > monde_shbin.s && $(CC) $(ARCH) -c monde_shbin.s -o monde_shbin.o
$(B)/$(NOM).elf: $(O)
	$(CC) $(LDFLAGS) $(O) -L$(DEVKITPRO)/portlibs/3ds/lib -L$(CTRULIB)/lib -lcurl -lmbedtls -lmbedx509 -lmbedcrypto -lz -lcitro3d -lctru -lm -o $@
$(NOM).smdh: icone.png
	smdhtool --create "Angel and The Life Broken" "Angel and The Life Broken" "NounoursCorp - DidiKaria" icone.png $@
$(NOM).3dsx: $(B)/$(NOM).elf $(NOM).smdh
	3dsxtool $< $@ --smdh=$(NOM).smdh --romfs=romfs
clean:
	rm -f $(B)/*
-include $(wildcard $(B)/*.d)
