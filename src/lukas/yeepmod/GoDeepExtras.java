package lukas.yeepmod;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.ContainerLevelAccess;
import net.minecraft.world.inventory.CraftingMenu;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;

/** Everything added in 1.14: more Go Deep blocks (listed in godeep_blocks.txt), working crafting tables, boomshrooms. */
public class GoDeepExtras implements ModInitializer {
    private static final Map<String, Block> BLOCKS = new HashMap<>();

    @Override
    public void onInitialize() {
        List<Item> tab = tab();
        try (var in = new BufferedReader(new InputStreamReader(GoDeepExtras.class.getResourceAsStream("/godeep_blocks.txt"), StandardCharsets.UTF_8))) {
            for (String line; (line = in.readLine()) != null; ) {
                if (line.isBlank()) continue;
                String[] f = line.split("\\|", -1);   // name|sound|strength|light|kind|parts|shape
                Item item = add(f[0], f[1], Float.parseFloat(f[2]), Integer.parseInt(f[3]), f[4], Integer.parseInt(f[5]), f[6]);
                if (tab != null) tab.add(item);
            }
        } catch (java.io.IOException e) {
            throw new java.io.UncheckedIOException(e);
        }

        Set<net.minecraft.resources.Identifier> tables = new HashSet<>();
        for (String n : new String[]{"stone_crafting_table", "primitive_crafting_table", "crafting_table_tier2", "crafting_table_tier3", "crafting_table_tier4"})
            tables.add(YeepMod.id(n));
        Block boom = BLOCKS.get("boomshroom");
        UseBlockCallback.EVENT.register((player, level, hand, hit) -> {
            if (player.isSpectator() || player.isShiftKeyDown()) return InteractionResult.PASS;
            BlockPos pos = hit.getBlockPos();
            Block b = level.getBlockState(pos).getBlock();
            if (tables.contains(BuiltInRegistries.BLOCK.getKey(b))) {
                if (!level.isClientSide()) openCrafting(player, level, pos, b);
                return InteractionResult.SUCCESS;
            }
            if (b == boom) {
                if (level instanceof ServerLevel s) {
                    double x = pos.getX() + .5, y = pos.getY() + .5, z = pos.getZ() + .5;
                    s.removeBlock(pos, false);
                    s.playSound(null, pos, GoDeepSounds.BOOM, SoundSource.BLOCKS, 1.5f, 1f);
                    s.explode(null, x, y, z, 2f, Level.ExplosionInteraction.NONE);   // knocks you about, never breaks blocks
                }
                return InteractionResult.SUCCESS;
            }
            return InteractionResult.PASS;
        });
    }

    private static void openCrafting(Player player, Level level, BlockPos pos, Block table) {
        player.openMenu(new SimpleMenuProvider((id, inv, p) -> new CraftingMenu(id, inv, ContainerLevelAccess.create(level, pos)) {
            @Override
            public boolean stillValid(Player who) {
                return level.getBlockState(pos).getBlock() == table
                        && who.distanceToSqr(pos.getX() + .5, pos.getY() + .5, pos.getZ() + .5) <= 64;
            }
        }, Component.translatable(table.getDescriptionId())));
    }

    private static Item add(String name, String sound, float strength, int light, String kind, int parts, String shape) {
        SoundType st = switch (sound) {
            case "metal" -> GoDeepSounds.METAL;
            case "stone" -> GoDeepSounds.STONE;
            case "dirt" -> GoDeepSounds.DIRT;
            case "vegetation" -> GoDeepSounds.GRASS;
            case "pot" -> GoDeepSounds.POT;
            default -> GoDeepSounds.WOOD;
        };
        BlockBehaviour.Properties p = BlockBehaviour.Properties.of().strength(strength).sound(st).noOcclusion();
        if (light > 0) p = p.lightLevel(s -> light);
        if (kind.equals("plant") || kind.startsWith("torch")) p = p.noCollision();
        ResourceKey<Block> key = ResourceKey.create(Registries.BLOCK, YeepMod.id(name));
        p = p.setId(key);
        String[] k = kind.split(",");
        Block block = switch (k[0]) {
            case "torch", "fire" -> new FlameBlock(p, shape, Double.parseDouble(k[1]), Double.parseDouble(k[2]), Double.parseDouble(k[3]), k[0].equals("fire"));
            default -> parts > 8 ? new BigShapeBlock(p, shape) : new ShapeBlock(p, shape);
        };
        Registry.register(BuiltInRegistries.BLOCK, key, block);
        BLOCKS.put(name, block);
        ResourceKey<Item> ik = ResourceKey.create(Registries.ITEM, YeepMod.id(name));
        Item item = new BlockItem(block, new Item.Properties().setId(ik).useBlockDescriptionPrefix());
        return Registry.register(BuiltInRegistries.ITEM, ik, item);
    }

    @SuppressWarnings("unchecked")
    private static List<Item> tab() {
        try {
            var f = YeepMod.class.getDeclaredField("GO_DEEP_ITEMS");
            f.setAccessible(true);
            return (List<Item>) f.get(null);
        } catch (ReflectiveOperationException e) {
            return null;
        }
    }
}
