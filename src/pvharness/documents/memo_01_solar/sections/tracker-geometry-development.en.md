The ground is flat and the axis horizontal. The ground coverage ratio is the collector width over the pitch between axes:

$$ GCR = \frac{W}{p} $$

The rotation that points the module at the sun, positive clockwise seen from the end of the axis (with an axis azimuth of 180° a positive rotation faces west), is the one of Marion and Dobos (NREL/TP-6A20-58891):

$$ R = \tan^{-1}\left[\tan\theta_z \, \sin(\gamma_s - \gamma_a)\right] $$

where $\theta_z$ is the solar zenith, $\gamma_s$ the solar azimuth and $\gamma_a$ the axis azimuth. With backtracking, when $\cos R < GCR$ the rotation is reduced to:

$$ R_{bt} = R - \mathrm{sgn}(R)\,\cos^{-1}\left(\frac{\cos R}{GCR}\right) $$

following the implementation of Anderson and Mikofski (NREL/TP-5K00-76626). The applied rotation is limited to $\pm @@MAX_ROTATION@@$°.
