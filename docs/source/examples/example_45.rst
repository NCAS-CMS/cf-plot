.. _example45:

Example 45: LaTeX typesetting
-----------------------------


.. code-block:: python
   :caption: Making a pair of plots with (enlarged) LaTeX mathematical
             typesetting in the titles

   fl = cf.read("cfplot_data/ggap.nc")
   u = fl.select_by_identity("eastward_wind")[0]
   v = fl.select_by_identity("northward_wind")[0]

   div = cf.div_xy(u, v, x_wrap=True, radius="earth")
   curl = cf.curl_xy(u, v, x_wrap=True, radius="earth")

   z_value = 200  # chosen Z value to plot the div and curl of

   cfp.setvars(
       use_tex=True,
       # Make font sizes larger than usual to make the symbols stand out
       text_fontsize=20,
       title_fontsize=30,
   )

   cfp.cscale("cmp_b2r")

   cfp.gopen(rows=2, orientation="portrait")

   cfp.gpos(1)
   cfp.con(
       div.subspace(Z=z_value),
       lines=False,
       colorbar_title=(r"$\nabla_h \cdot \mathbf{V}_h$ ($\mathrm{s}^{-1}$)"),
       title=(
           r"Wind horizontal divergence,"
           "\n"
           rf"$\nabla_h \cdot \mathbf{{V}}_h$ "
           rf"at $p = {z_value}\;\mathrm{{mbar}}$"
       ),
       colorbar_fontsize=20,
   )

   cfp.gpos(2)

   # This time set the number of colours below and above the midpoint to
   # move the centre (white colour) close to zero, for more comparable
   # midpoint of colour scales across the two plots shown adjacently.
   cfp.cscale("cmp_b2r", below=9, above=6)
   cfp.con(
       curl.subspace(Z=z_value),
       lines=False,
       colorbar_title=(
           r"$\zeta = (\nabla_h \times \mathbf{V}_h)"
           r"\cdot \mathbf{k}$ ($\mathrm{s}^{-1}$)"
       ),
       title=(
           r"Wind relative vorticity, "
           rf"$\zeta$ at $p = {z_value}\;\mathrm{{mbar}}$"
       ),
       colorbar_fontsize=20,
   )

   cfp.gclose()


.. figure:: /../../tests/v350-controlled-env-ref-images/ref_fig_45.png
