.class final Lcom/modmenu/MenuClickListener;
.super Ljava/lang/Object;
.implements Landroid/view/View$OnClickListener;

.field private final activity:Landroid/app/Activity;

.method constructor <init>(Landroid/app/Activity;)V
    .locals 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    iput-object p1, p0, Lcom/modmenu/MenuClickListener;->activity:Landroid/app/Activity;
    return-void
.end method

.method public onClick(Landroid/view/View;)V
    .locals 8
    iget-object v0, p0, Lcom/modmenu/MenuClickListener;->activity:Landroid/app/Activity;
    new-instance v1, Landroid/app/AlertDialog$Builder;
    invoke-direct {v1, v0}, Landroid/app/AlertDialog$Builder;-><init>(Landroid/content/Context;)V
    const-string v2, "MOD MENU"
    invoke-virtual {v1, v2}, Landroid/app/AlertDialog$Builder;->setTitle(Ljava/lang/CharSequence;)Landroid/app/AlertDialog$Builder;

    const/4 v2, 0x2
    new-array v3, v2, [Ljava/lang/CharSequence;
    const-string v4, "Crosshair"
    const/4 v5, 0x0
    aput-object v4, v3, v5
    const-string v4, "Screen dim"
    const/4 v6, 0x1
    aput-object v4, v3, v6
    new-array v4, v2, [Z
    sget-boolean v2, Lcom/modmenu/OverlayMenu;->crosshair:Z
    aput-boolean v2, v4, v5
    sget-boolean v2, Lcom/modmenu/OverlayMenu;->dim:Z
    aput-boolean v2, v4, v6

    new-instance v2, Lcom/modmenu/ToggleListener;
    invoke-direct {v2}, Lcom/modmenu/ToggleListener;-><init>()V
    invoke-virtual {v1, v3, v4, v2}, Landroid/app/AlertDialog$Builder;->setMultiChoiceItems([Ljava/lang/CharSequence;[ZLandroid/content/DialogInterface$OnMultiChoiceClickListener;)Landroid/app/AlertDialog$Builder;
    invoke-virtual {v1}, Landroid/app/AlertDialog$Builder;->show()Landroid/app/AlertDialog;
    return-void
.end method
