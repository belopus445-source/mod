.class public final Lcom/modmenu/OverlayMenu;
.super Ljava/lang/Object;

.field private static activity:Landroid/app/Activity;
.field private static crosshair:Z
.field private static dim:Z
.field private static hud:Lcom/modmenu/HudView;
.field private static launcher:Landroid/widget/Button;

.method private constructor <init>()V
    .locals 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    return-void
.end method

.method public static show(Landroid/app/Activity;)V
    .locals 7
    if-eqz p0, :done
    sget-object v0, Lcom/modmenu/OverlayMenu;->launcher:Landroid/widget/Button;
    if-nez v0, :done
    sput-object p0, Lcom/modmenu/OverlayMenu;->activity:Landroid/app/Activity;

    new-instance v0, Lcom/modmenu/HudView;
    invoke-direct {v0, p0}, Lcom/modmenu/HudView;-><init>(Landroid/content/Context;)V
    sput-object v0, Lcom/modmenu/OverlayMenu;->hud:Lcom/modmenu/HudView;
    const/16 v1, 0x8
    invoke-virtual {v0, v1}, Landroid/view/View;->setVisibility(I)V
    const/4 v1, -0x1
    const/4 v2, -0x1
    new-instance v3, Landroid/widget/FrameLayout$LayoutParams;
    invoke-direct {v3, v1, v2}, Landroid/widget/FrameLayout$LayoutParams;-><init>(II)V
    invoke-virtual {p0, v0, v3}, Landroid/app/Activity;->addContentView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    new-instance v0, Landroid/widget/Button;
    invoke-direct {v0, p0}, Landroid/widget/Button;-><init>(Landroid/content/Context;)V
    const-string v1, "M"
    invoke-virtual {v0, v1}, Landroid/widget/Button;->setText(Ljava/lang/CharSequence;)V
    const/4 v1, -0x1
    invoke-virtual {v0, v1}, Landroid/widget/Button;->setTextColor(I)V
    new-instance v1, Lcom/modmenu/MenuClickListener;
    invoke-direct {v1, p0}, Lcom/modmenu/MenuClickListener;-><init>(Landroid/app/Activity;)V
    invoke-virtual {v0, v1}, Landroid/view/View;->setOnClickListener(Landroid/view/View$OnClickListener;)V
    sput-object v0, Lcom/modmenu/OverlayMenu;->launcher:Landroid/widget/Button;

    const/16 v1, 0x38
    invoke-static {p0, v1}, Lcom/modmenu/OverlayMenu;->dp(Landroid/app/Activity;I)I
    move-result v1
    new-instance v2, Landroid/widget/FrameLayout$LayoutParams;
    const/4 v3, 0x3
    invoke-direct {v2, v1, v1, v3}, Landroid/widget/FrameLayout$LayoutParams;-><init>(III)V
    const/16 v3, 0x10
    invoke-static {p0, v3}, Lcom/modmenu/OverlayMenu;->dp(Landroid/app/Activity;I)I
    move-result v3
    const/16 v4, 0x58
    invoke-static {p0, v4}, Lcom/modmenu/OverlayMenu;->dp(Landroid/app/Activity;I)I
    move-result v4
    const/4 v5, 0x0
    invoke-virtual {v2, v3, v4, v5, v5}, Landroid/view/ViewGroup$MarginLayoutParams;->setMargins(IIII)V
    invoke-virtual {p0, v0, v2}, Landroid/app/Activity;->addContentView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    :done
    return-void
.end method

.method public static hide(Landroid/app/Activity;)V
    .locals 2
    sget-object v0, Lcom/modmenu/OverlayMenu;->launcher:Landroid/widget/Button;
    invoke-static {v0}, Lcom/modmenu/OverlayMenu;->remove(Landroid/view/View;)V
    sget-object v0, Lcom/modmenu/OverlayMenu;->hud:Lcom/modmenu/HudView;
    invoke-static {v0}, Lcom/modmenu/OverlayMenu;->remove(Landroid/view/View;)V
    const/4 v0, 0x0
    sput-object v0, Lcom/modmenu/OverlayMenu;->launcher:Landroid/widget/Button;
    sput-object v0, Lcom/modmenu/OverlayMenu;->hud:Lcom/modmenu/HudView;
    sput-object v0, Lcom/modmenu/OverlayMenu;->activity:Landroid/app/Activity;
    sput-boolean v0, Lcom/modmenu/OverlayMenu;->crosshair:Z
    sput-boolean v0, Lcom/modmenu/OverlayMenu;->dim:Z
    return-void
.end method

.method private static remove(Landroid/view/View;)V
    .locals 2
    if-eqz p0, :done
    invoke-virtual {p0}, Landroid/view/View;->getParent()Landroid/view/ViewParent;
    move-result-object v0
    instance-of v1, v0, Landroid/view/ViewGroup;
    if-eqz v1, :done
    check-cast v0, Landroid/view/ViewGroup;
    invoke-virtual {v0, p0}, Landroid/view/ViewGroup;->removeView(Landroid/view/View;)V
    :done
    return-void
.end method

.method private static dp(Landroid/app/Activity;I)I
    .locals 2
    invoke-virtual {p0}, Landroid/app/Activity;->getResources()Landroid/content/res/Resources;
    move-result-object v0
    invoke-virtual {v0}, Landroid/content/res/Resources;->getDisplayMetrics()Landroid/util/DisplayMetrics;
    move-result-object v0
    iget v0, v0, Landroid/util/DisplayMetrics;->density:F
    int-to-float v1, p1
    mul-float/2addr v1, v0
    float-to-int v1, v1
    return v1
.end method
