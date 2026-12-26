package lukas.yeepmod;

import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.level.block.SoundType;

/** Sounds ripped from Go Deep. Field names match the vanilla ones YeepMod used, so its older blocks use these too. */
public final class GoDeepSounds {
    private static final java.util.Map<String, SoundEvent> EVENTS = new java.util.HashMap<>();   // must stay first
    public static final SoundType WOOD = type("wood"), METAL = type("metal"), STONE = type("stone"), GLASS = type("glass"),
            DIRT = type("dirt"), GRASS = type("vegetation"), CROP = GRASS, GRAVEL = DIRT, ROOTED_DIRT = DIRT, COPPER = METAL,
            POT = new SoundType(1f, 1f, event("pot_break"), event("stone_hit"), event("stone_hit"), event("stone_hit"), event("stone_hit"));
    public static final SoundEvent BOOM = event("boom"), FIRE = event("fire");

    private static SoundType type(String n) {
        SoundEvent hit = event(n + "_hit");
        return new SoundType(1f, 1f, event(n + "_break"), hit, hit, hit, hit);
    }

    private static SoundEvent event(String n) {
        // registry values can't be read back until loading ends, so remember them here
        return EVENTS.computeIfAbsent(n, k -> Registry.register(BuiltInRegistries.SOUND_EVENT, YeepMod.id(k), SoundEvent.createVariableRangeEvent(YeepMod.id(k))));
    }
}
