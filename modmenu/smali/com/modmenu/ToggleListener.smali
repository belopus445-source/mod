.class final Lcom/modmenu/ToggleListener;
.super Ljava/lang/Object;
.implements Landroid/content/DialogInterface$OnMultiChoiceClickListener;

.method constructor <init>()V
    .locals 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    return-void
.end method

.method public onClick(Landroid/content/DialogInterface;IZ)V
    .locals 3
    if-nez p2, :screen_dim
    sput-boolean p3, Lcom/modmenu/OverlayMenu;->crosshair:Z
    goto :refresh

    :screen_dim
    const/4 v0, 0x1
    if-ne p2, v0, :refresh
    sput-boolean p3, Lcom/modmenu/OverlayMenu;->dim:Z

    :refresh
    sget-object v0, Lcom/modmenu/OverlayMenu;->hud:Lcom/modmenu/HudView;
    if-eqz v0, :done
    sget-boolean v1, Lcom/modmenu/OverlayMenu;->crosshair:Z
    if-nez v1, :visible
    sget-boolean v1, Lcom/modmenu/OverlayMenu;->dim:Z
    if-nez v1, :visible
    const/16 v1, 0x8
    goto :set_visibility

    :visible
    const/4 v1, 0x0

    :set_visibility
    invoke-virtual {v0, v1}, Landroid/view/View;->setVisibility(I)V
    invoke-virtual {v0}, Landroid/view/View;->invalidate()V
    :done
    return-void
.end method
