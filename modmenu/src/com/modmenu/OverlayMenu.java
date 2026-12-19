package com.modmenu;

import android.app.Activity;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.PixelFormat;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Handler;
import android.os.Looper;
import android.util.Log;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.view.Window;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.Switch;
import android.widget.TextView;

import java.util.Map;
import java.util.WeakHashMap;

/** In-app visual overlay. It changes no game state or native code. */
public final class OverlayMenu {
    private static final String TAG = "ModMenu";
    private static final Handler MAIN = new Handler(Looper.getMainLooper());
    private static final Map<Activity, Controller> CONTROLLERS = new WeakHashMap<>();

    private OverlayMenu() { }

    public static void show(final Activity activity) {
        if (activity == null) return;
        if (Looper.myLooper() != Looper.getMainLooper()) {
            MAIN.post(() -> show(activity));
            return;
        }
        synchronized (CONTROLLERS) {
            if (activity.isFinishing() || activity.isDestroyed() || CONTROLLERS.containsKey(activity)) return;
            try {
                CONTROLLERS.put(activity, new Controller(activity));
            } catch (RuntimeException error) {
                CONTROLLERS.remove(activity);
                Log.e(TAG, "Overlay could not be attached", error);
            }
        }
    }

    public static void hide(final Activity activity) {
        if (activity == null) return;
        if (Looper.myLooper() != Looper.getMainLooper()) {
            MAIN.post(() -> hide(activity));
            return;
        }
        synchronized (CONTROLLERS) {
            Controller controller = CONTROLLERS.remove(activity);
            if (controller != null) controller.close();
        }
    }

    private static final class Controller {
        private final Activity activity;
        private final WindowManager windowManager;
        private final int flags;
        private final HudView hud;
        private final Button launcher;
        private LinearLayout panel;
        private boolean panelAttached;
        private boolean crosshairEnabled;
        private boolean dimEnabled;

        Controller(Activity activity) {
            this.activity = activity;
            this.windowManager = activity.getWindowManager();
            if (windowManager == null) throw new IllegalStateException("WindowManager unavailable");
            Window window = activity.getWindow();
            int uiFlags = window == null ? 0 : window.getDecorView().getSystemUiVisibility();
            this.flags = uiFlags;
            this.hud = new HudView(activity);
            this.hud.setVisibility(View.GONE);
            windowManager.addView(hud, fullScreenParams());

            this.launcher = new Button(activity);
            launcher.setText("M");
            launcher.setTextColor(Color.WHITE);
            launcher.setTextSize(TypedValue.COMPLEX_UNIT_SP, 16);
            launcher.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
            launcher.setAllCaps(false);
            launcher.setPadding(dp(0), dp(0), dp(0), dp(0));
            launcher.setBackground(roundRect(Color.rgb(42, 201, 138), dp(28)));
            launcher.setElevation(dp(8));
            launcher.setOnClickListener(view -> togglePanel());
            WindowManager.LayoutParams launcherParams = appParams(dp(52), dp(52));
            launcherParams.gravity = Gravity.TOP | Gravity.START;
            launcherParams.x = dp(18);
            launcherParams.y = dp(88);
            try {
                windowManager.addView(launcher, launcherParams);
            } catch (RuntimeException error) {
                try {
                    windowManager.removeView(hud);
                } catch (RuntimeException cleanupError) {
                    error.addSuppressed(cleanupError);
                }
                throw error;
            }
            buildPanel();
        }

        private void buildPanel() {
            panel = new LinearLayout(activity);
            panel.setOrientation(LinearLayout.VERTICAL);
            panel.setPadding(dp(16), dp(14), dp(16), dp(12));
            panel.setBackground(roundRect(Color.rgb(22, 27, 33), dp(14)));
            panel.setElevation(dp(12));

            TextView title = new TextView(activity);
            title.setText("MOD MENU");
            title.setTextColor(Color.WHITE);
            title.setTextSize(TypedValue.COMPLEX_UNIT_SP, 15);
            title.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
            title.setPadding(0, 0, 0, dp(7));
            panel.addView(title, new LinearLayout.LayoutParams(-1, -2));

            TextView subtitle = new TextView(activity);
            subtitle.setText("Visual overlay controls");
            subtitle.setTextColor(Color.rgb(166, 179, 191));
            subtitle.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12);
            subtitle.setPadding(0, 0, 0, dp(8));
            panel.addView(subtitle, new LinearLayout.LayoutParams(-1, -2));

            addToggle("Crosshair", false, enabled -> {
                crosshairEnabled = enabled;
                updateHud();
            });
            addToggle("Screen dim", false, enabled -> {
                dimEnabled = enabled;
                updateHud();
            });

            Button close = new Button(activity);
            close.setText("Close");
            close.setTextColor(Color.WHITE);
            close.setTextSize(TypedValue.COMPLEX_UNIT_SP, 13);
            close.setAllCaps(false);
            close.setBackground(roundRect(Color.rgb(55, 66, 77), dp(9)));
            close.setOnClickListener(view -> hidePanel());
            LinearLayout.LayoutParams closeParams = new LinearLayout.LayoutParams(-1, dp(40));
            closeParams.topMargin = dp(6);
            panel.addView(close, closeParams);
        }

        private void addToggle(String label, boolean initialValue, ToggleListener listener) {
            Switch toggle = new Switch(activity);
            toggle.setText(label);
            toggle.setTextColor(Color.WHITE);
            toggle.setTextSize(TypedValue.COMPLEX_UNIT_SP, 14);
            toggle.setChecked(initialValue);
            toggle.setPadding(0, dp(4), 0, dp(4));
            toggle.setOnCheckedChangeListener((button, enabled) -> listener.onChanged(enabled));
            panel.addView(toggle, new LinearLayout.LayoutParams(-1, -2));
        }

        private void togglePanel() {
            if (panelAttached) hidePanel(); else showPanel();
        }

        private void showPanel() {
            if (panelAttached) return;
            WindowManager.LayoutParams params = appParams(dp(252), -2);
            params.gravity = Gravity.TOP | Gravity.START;
            params.x = dp(18);
            params.y = dp(148);
            try {
                windowManager.addView(panel, params);
                panelAttached = true;
            } catch (RuntimeException error) {
                Log.e(TAG, "Menu panel could not be attached", error);
            }
        }

        private void hidePanel() {
            if (!panelAttached) return;
            try {
                windowManager.removeView(panel);
            } catch (RuntimeException error) {
                Log.w(TAG, "Menu panel was already detached", error);
            } finally {
                panelAttached = false;
            }
        }

        private void updateHud() {
            hud.setVisibility(crosshairEnabled || dimEnabled ? View.VISIBLE : View.GONE);
            hud.invalidate();
        }

        private WindowManager.LayoutParams fullScreenParams() {
            WindowManager.LayoutParams params = appParams(-1, -1);
            params.gravity = Gravity.TOP | Gravity.START;
            params.flags |= WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE
                    | WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN
                    | WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS;
            return params;
        }

        private WindowManager.LayoutParams appParams(int width, int height) {
            WindowManager.LayoutParams params = new WindowManager.LayoutParams(
                    width,
                    height,
                    WindowManager.LayoutParams.TYPE_APPLICATION,
                    WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE
                            | WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL
                            | WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN,
                    PixelFormat.TRANSLUCENT);
            params.systemUiVisibility = flags;
            return params;
        }

        private int dp(float value) {
            return Math.round(TypedValue.applyDimension(
                    TypedValue.COMPLEX_UNIT_DIP, value, activity.getResources().getDisplayMetrics()));
        }

        private void close() {
            hidePanel();
            try {
                windowManager.removeView(launcher);
            } catch (RuntimeException error) {
                Log.w(TAG, "Launcher was already detached", error);
            }
            try {
                windowManager.removeView(hud);
            } catch (RuntimeException error) {
                Log.w(TAG, "HUD was already detached", error);
            }
        }

        private GradientDrawable roundRect(int color, int radius) {
            GradientDrawable drawable = new GradientDrawable();
            drawable.setColor(color);
            drawable.setCornerRadius(radius);
            return drawable;
        }

        private interface ToggleListener {
            void onChanged(boolean enabled);
        }

        private final class HudView extends View {
            private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
            private final float density;

            HudView(Activity context) {
                super(context);
                density = getResources().getDisplayMetrics().density;
                setLayerType(View.LAYER_TYPE_HARDWARE, null);
            }

            @Override
            protected void onDraw(Canvas canvas) {
                super.onDraw(canvas);
                if (dimEnabled) {
                    paint.setColor(Color.argb(56, 0, 0, 0));
                    paint.setStyle(Paint.Style.FILL);
                    canvas.drawRect(0, 0, getWidth(), getHeight(), paint);
                }
                if (crosshairEnabled) drawCrosshair(canvas);
            }

            private void drawCrosshair(Canvas canvas) {
                float centerX = getWidth() * 0.5f;
                float centerY = getHeight() * 0.5f;
                float gap = 4 * density;
                float reach = 15 * density;
                float stroke = 2.5f * density;
                paint.setStyle(Paint.Style.STROKE);
                paint.setStrokeCap(Paint.Cap.ROUND);
                paint.setStrokeWidth(stroke + density * 1.5f);
                paint.setColor(Color.BLACK);
                drawSegments(canvas, centerX, centerY, gap, reach);
                paint.setStrokeWidth(stroke);
                paint.setColor(Color.WHITE);
                drawSegments(canvas, centerX, centerY, gap, reach);
            }

            private void drawSegments(Canvas canvas, float cx, float cy, float gap, float reach) {
                canvas.drawLine(cx, cy - gap, cx, cy - reach, paint);
                canvas.drawLine(cx, cy + gap, cx, cy + reach, paint);
                canvas.drawLine(cx - gap, cy, cx - reach, cy, paint);
                canvas.drawLine(cx + gap, cy, cx + reach, cy, paint);
            }
        }
    }
}
