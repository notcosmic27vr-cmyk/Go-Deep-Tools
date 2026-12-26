package lukas.yeepmod;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;

/** A shape that burns: flame and smoke at a point given in the model's own (south-facing) space. */
public class FlameBlock extends ShapeBlock {
    private final double x, y, z;
    private final boolean big;

    public FlameBlock(BlockBehaviour.Properties p, String shape, double x, double y, double z, boolean big) {
        super(p, shape);
        this.x = x; this.y = y; this.z = z; this.big = big;
    }

    @Override
    public void animateTick(BlockState s, Level level, BlockPos pos, RandomSource r) {
        if (s.getValue(PART) != 0) return;
        double a = x, b = z;
        Direction f = s.getValue(FACING);
        int turns = f == Direction.WEST ? 1 : f == Direction.NORTH ? 2 : f == Direction.EAST ? 3 : 0;
        for (int i = 0; i < turns; i++) { double t = 1 - b; b = a; a = t; }
        double px = pos.getX() + a, py = pos.getY() + y, pz = pos.getZ() + b;
        int n = big ? 4 : 1;
        for (int i = 0; i < n; i++) {
            double spread = big ? .5 : .02;
            double ox = (r.nextDouble() - .5) * spread, oz = (r.nextDouble() - .5) * spread;
            level.addParticle(ParticleTypes.FLAME, px + ox, py, pz + oz, 0, big ? .03 : 0, 0);
            level.addParticle(ParticleTypes.SMOKE, px + ox, py + .1, pz + oz, 0, big ? .05 : 0, 0);
        }
        if (big && r.nextInt(12) == 0) level.playLocalSound(px, py, pz, GoDeepSounds.FIRE, SoundSource.BLOCKS, .5f, 1f, false);
    }
}
