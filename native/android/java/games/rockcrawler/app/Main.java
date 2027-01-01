package games.rockcrawler.app;

import android.os.Bundle;
import android.view.DisplayCutout;
import android.view.WindowInsets;
import org.libsdl.app.SDLActivity;

/** Starts the game, which is all in libmain.so. SDL does the window, the sound, fingers, letters and controllers. */
public class Main extends SDLActivity {
    @Override protected String[] getLibraries() { return new String[] { "SDL2", "main" }; }

    @Override protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        if (mBrokenLibraries) return;
        // Without it Android draws a green frame round the picture as soon as a key or a controller is used.
        mSurface.setDefaultFocusHighlightEnabled(false);
        getWindow().getDecorView().setOnApplyWindowInsetsListener((v, i) -> { tell(i); return v.onApplyWindowInsets(i); });
    }

    // The first time may have been before the window lay on its side.
    @Override public void onWindowFocusChanged(boolean has) {
        super.onWindowFocusChanged(has);
        if (has && !mBrokenLibraries) getWindow().getDecorView().post(() -> tell(getWindow().getDecorView().getRootWindowInsets()));
    }

    /** What a camera or round corners take from the picture, for the menu and the sticks. The sides count alike: the phone can be turned round. */
    private static void tell(WindowInsets i) {
        DisplayCutout c = i == null ? null : i.getDisplayCutout();
        int side = c == null ? 0 : Math.max(c.getSafeInsetLeft(), c.getSafeInsetRight());
        nativeSetenv("CRAWLER_EDGES", side + "," + (c == null ? 0 : c.getSafeInsetTop()) + "," + (c == null ? 0 : c.getSafeInsetBottom()));
    }

    /** The next start gets a fresh process. */
    @Override protected void onDestroy() { super.onDestroy(); System.exit(0); }
}
