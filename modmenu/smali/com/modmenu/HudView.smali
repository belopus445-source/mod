.class final Lcom/modmenu/HudView;
.super Landroid/view/View;

.field private final paint:Landroid/graphics/Paint;

.method constructor <init>(Landroid/content/Context;)V
    .locals 2
    invoke-direct {p0, p1}, Landroid/view/View;-><init>(Landroid/content/Context;)V
    new-instance v0, Landroid/graphics/Paint;
    const/4 v1, 0x3
    invoke-direct {v0, v1}, Landroid/graphics/Paint;-><init>(I)V
    const/4 v1, -0x1
    invoke-virtual {v0, v1}, Landroid/graphics/Paint;->setColor(I)V
    const/high16 v1, 0x40400000
    invoke-virtual {v0, v1}, Landroid/graphics/Paint;->setStrokeWidth(F)V
    iput-object v0, p0, Lcom/modmenu/HudView;->paint:Landroid/graphics/Paint;
    return-void
.end method

.method protected onDraw(Landroid/graphics/Canvas;)V
    .locals 13
    invoke-super {p0, p1}, Landroid/view/View;->onDraw(Landroid/graphics/Canvas;)V
    sget-boolean v0, Lcom/modmenu/OverlayMenu;->dim:Z
    if-eqz v0, :crosshair
    const v0, 0x38000000
    invoke-virtual {p1, v0}, Landroid/graphics/Canvas;->drawColor(I)V

    :crosshair
    sget-boolean v0, Lcom/modmenu/OverlayMenu;->crosshair:Z
    if-eqz v0, :done
    invoke-virtual {p0}, Landroid/view/View;->getWidth()I
    move-result v0
    int-to-float v0, v0
    const/high16 v1, 0x3f000000
    mul-float/2addr v0, v1
    invoke-virtual {p0}, Landroid/view/View;->getHeight()I
    move-result v1
    int-to-float v1, v1
    const/high16 v2, 0x3f000000
    mul-float/2addr v1, v2
    const/high16 v2, 0x40800000
    const/high16 v3, 0x41a00000
    iget-object v4, p0, Lcom/modmenu/HudView;->paint:Landroid/graphics/Paint;
    sget-object v5, Landroid/graphics/Paint$Style;->STROKE:Landroid/graphics/Paint$Style;
    invoke-virtual {v4, v5}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V

    sub-float v5, v1, v2
    sub-float v6, v1, v3
    move-object v7, p1
    move v8, v0
    move v9, v5
    move v10, v0
    move v11, v6
    move-object v12, v4
    invoke-virtual/range {v7 .. v12}, Landroid/graphics/Canvas;->drawLine(FFFFLandroid/graphics/Paint;)V
    add-float v5, v1, v2
    add-float v6, v1, v3
    move-object v7, p1
    move v8, v0
    move v9, v5
    move v10, v0
    move v11, v6
    move-object v12, v4
    invoke-virtual/range {v7 .. v12}, Landroid/graphics/Canvas;->drawLine(FFFFLandroid/graphics/Paint;)V
    sub-float v5, v0, v2
    sub-float v6, v0, v3
    move-object v7, p1
    move v8, v5
    move v9, v1
    move v10, v6
    move v11, v1
    move-object v12, v4
    invoke-virtual/range {v7 .. v12}, Landroid/graphics/Canvas;->drawLine(FFFFLandroid/graphics/Paint;)V
    add-float v5, v0, v2
    add-float v6, v0, v3
    move-object v7, p1
    move v8, v5
    move v9, v1
    move v10, v6
    move v11, v1
    move-object v12, v4
    invoke-virtual/range {v7 .. v12}, Landroid/graphics/Canvas;->drawLine(FFFFLandroid/graphics/Paint;)V

    :done
    return-void
.end method
