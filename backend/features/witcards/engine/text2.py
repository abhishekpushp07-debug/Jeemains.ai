"""Phase 61 content engine v2: NCERT-grounded witcard.v3 cards (title, gist, core 60-120 words, formula, worked example,
shortcut, insight, trap only when real, ncert, figure = a Figure Kit spec). Grounding: the NCERT chapter text (ncert.nic.in,
fetched once, robots respected, cached; a refusal is recorded and never bypassed) else OpenStax text pages (CC BY 4.0).
Written in our own words: a card with a run of 12+ words copied from its source text is rejected (REQ-1273)."""
import json
import re

from . import kit
from .text import OS, OPENSTAX, page_notes

MODELS = {"haiku": ("anthropic", "claude-haiku-5-5"), "gemini": ("gemini", "gemini-3-flash-preview"), "sonnet": ("anthropic", "claude-sonnet-5-5")}
NCERT_PDF = {"jee-phy-11-laws-of-motion": "https://ncert.nic.in/textbook/pdf/keph104.pdf"}  # Class 11 Physics Part I, Ch 4

SYSTEM = ("You are India's best JEE / NEET physics teacher writing revision cards from the NCERT textbook. Every fact, number, unit "
          "and sign must be exactly right. Write in your own words: never copy a sentence or a long phrase from the source text. "
          "Reply with JSON only.")

KIT_DOC = """FIGURE (field "figure"): a Figure Kit spec. Our code draws it; you only say WHAT is in the picture. The code computes all
geometry: weight starts at the body's centre and points straight down, "normal" is perpendicular to the surface, "up_slope" /
"down_slope" lie along it, "string" lies along the body's string. Labels in NCERT notation (N, f, mg, T, F, v, a, θ, m₁, m₂, μ).
The figure must show THIS card's own idea (one card, one figure; never a generic picture). Families:
- {"family":"mechanics","surface":{"type":"floor"|"incline"|"table"|"none","angle":30,"rises":"right"|"left"},"ceiling":bool,"wall":bool,
   "pulleys":[{"id":"P"}],"bodies":[{"id":"A","shape":"block"|"ball"|"car","label":"m","on":"surface"|"hang"|"free","t":0.5 (place along the
   surface 0..1),"pulley":"P" (hang over it),"from_x":0.5,"angle":0 (string from vertical, deg),"length":0.5,"orbit":bool (conical
   pendulum circle),"x":0.5,"y":0.5 (free)}],"strings":[{"from":"A","over":"P"}],"springs":[{"from":"wall"|"ceiling","to":"A"}],
   "forces":[{"on":"A","dir":"down"|"up"|"left"|"right"|"normal"|"into"|"up_slope"|"down_slope"|"string"|"toward:B"|"away:B"|<deg from +x,
   anticlockwise>,"label":"mg","kind":"force"|"velocity"|"accel","len":1.0,"at":"centre"|"contact"}],"notes":[{"x":0.5,"y":0.1,"text":"short"}]}
- {"family":"circle","plane":"vertical"|"horizontal","string":bool,"bodies":[{"id":"P","at_deg":90,"label":"m"}],"forces":[{"on":"P",
   "dir":"centre"|"out"|"tangent"|"tangent_back"|"down"|"up","label":"T","kind":"force"|"velocity"}],"radius_label":"r"}
- {"family":"collision","before":[{"label":"m₁","v":"u₁","dir":"right"|"left","size":1}],"after":[...],"stuck":bool}
- {"family":"vectors","vectors":[{"deg":30,"mag":10,"label":"F","components":bool,"x_comp":"F cos θ","y_comp":"F sin θ","angle_label":"θ"}],
   "resultant":"R" or null}
- {"family":"graph","x":{"label":"t (s)","min":0,"max":5},"y":{"label":"v (m/s)","min":0,"max":10},"curves":[{"fn":"2*x+1","label":"..."}],
   "shade":{"fn":"...","from":0,"to":4,"label":"area = Δx"},"points":[{"x":2,"y":5,"label":"P"}],"bars":[{"x":1,"y":3,"label":"A"}]}
   (fn uses x, + - * / ** and sin cos tan exp log sqrt pi)
- {"family":"torque","angle":30,"dir":"up"|"down","r_label":"r = 0.5 m","label":"F = 10 N","couple":false} : pivoted rod, force at the end, lever arm r⊥ drawn by code
- {"family":"rollslip","dir":"right","v":"v"} : rolling without slipping: top 2v, centre v, contact point at rest, ω by code
- {"family":"moi","shape":"ring"|"disc"|"rod_centre"|"rod_end"|"sphere"|"shell","parallel_d":false} : body + axis + I formula (parallel axis I + Md²)
- {"family":"angmom","spin":"ccw"|"cw","label":"L = I ω"} : spinning disc, L along the axis by the right-hand rule
- {"family":"com","masses":[{"m":2,"x":0},{"m":3,"x":4}]} : point masses on a line, centre of mass computed and marked
- {"family":"orbit","e":0.5,"areas":true} : Kepler ellipse, Sun at a focus, perihelion / aphelion, equal-area sectors
- {"family":"escape","orbit_label":"v₀ = √(GM/r)","escape_label":"vₑ = √(2GM/R)"} : orbital vs escape speed around a planet
- {"family":"wire","L":"L = 2 m","dL":"ΔL = 1 mm","load":"F = 100 N"} : wire under load from a rigid support
- {"family":"deform","kind":"shear"|"bulk"} : shear (top face displaced Δx, angle θ) or bulk (pressure on all faces)
- {"family":"projectile","u":20,"angle":45,"g":10} : path, R and H computed by code, vₓ / v_y components along the path
- {"family":"relvel","v_rain":3,"v_man":4} : rain-umbrella / river-boat vector triangle, v_rel and its angle computed by code
- {"family":"cross","angle":60,"order":"a×b"|"b×a"} : a, b in the plane, parallelogram area, product along z (⊙ out / ⊗ in)
- {"family":"beam","length":4,"pivot":2,"supports":[0,4],"forces":[{"x":0,"F":-30,"label":"30 N"}]} : beam / see-saw / lever, F<0 down, F>0 up; net torque by code
- {"family":"vcircle","v_top":"v ≥ √(gR)","v_bottom":"v ≥ √(5gR)"} : vertical circle on a string, mg and T at top and bottom
- {"family":"collision2d","theta1":30,"theta2":45} : m₁ hits m₂ at rest, v₁ above / v₂ below the axis
- {"family":"satellite","h":"h = 600 km","v":"v₀ = √(GM/r)"} : circular orbit r = R + h, gravity inward, v tangential
- {"family":"shell","inside":"inside: F = 0","outside":"outside: F = GMm/r²"} : shell theorem
- {"family":"moduli","Y":200,"nu":0.3} : Y / B / G blocks (stress–strain slope each), Y = 3B(1 − 2ν) = 2G(1 + ν); B, G computed when Y, ν given
- {"family":"beamsag","support":"cantilever"|"simple","load":"W","L":"span L"} : bent beam under load, sag δ = WL³/(3YI) or WL³/(48YI)
- {"family":"ibeam","b":10,"d":20,"t":2,"f":2} : I-section vs a solid bar of the same area, I computed by code
- {"family":"comcont","kind":"rod"|"semi_ring"|"semi_disc"|"hemisphere"|"hemi_shell","n":1} : continuous-body CM (rod λ = λ₀(x/L)ⁿ, 2R/π, 4R/3π, 3R/8, R/2)
- {"family":"crossgrid","A":[1,2,3],"B":[4,5,6]} : A × B determinant grid, components computed by code
- {"family":"cavendish"} : torsion balance top view, attractions forming a couple, twist θ, mirror and light spot
- {"family":"transfer","r1":1,"r2":2} : two circular orbits + the transfer ellipse, Δv at both ends, E = −GMm/2r
- {"family":"power","kind":"units"|"rating","P":60,"hours":5,"device":"bulb"} : W / hp / kWh conversion blocks, or a rating plate P × t = energy
- {"family":"hydro","kind":"depth"|"manometer"|"hydraulic"|"venturi"|"capillary"|"drop"|"bubble","rho":1000,"depth":10,"P0":100000,"F1":100,"A1":0.01,"A2":0.5,"v1":2} : fluid statics / flow; P, F₂, v₂ computed when the numbers are given
- {"family":"expansion","alpha":1.2e-5,"L0":2,"dT":50} : rod at T₁ and T₂, ΔL = αL₀ΔT computed
- {"family":"conduction","kind":"slab"|"composite","T1":100,"T2":0,"k1":200,"k2":50,"L1":0.1,"L2":0.1} : heat current through a slab / two-layer wall, junction T computed
- {"family":"thermometer","C":37} : °C / °F / K columns with the reading converted by code
- {"family":"engine","kind":"engine"|"fridge","QH":1000,"QC":600} : reservoirs, Q_H, Q_C, W; η or COP computed
- {"family":"gasbox"} : molecules in a box, a wall collision Δp = 2mvₓ (kinetic theory)
- {"family":"pendulum","angle":20,"L":1,"g":9.8} : simple pendulum, mg, T, restoring mg sin θ; period computed
- {"family":"shm","kind":"spring"|"circle","x_sign":1,"m":1,"k":100} : spring-block with F = −kx toward x = 0 (period computed), or SHM as projection of circular motion
- {"family":"skeletal","smiles":"CC(=O)O","name":"ethanoic acid"} | {"family":"skeletal","resonance":["[O-]C=O","O=C[O-]"]} : RDKit skeletal from a VALID SMILES (stereo wedges from @/@@, / \\), condensed formula by code
- {"family":"scheme","reactants":["[OH-]","CBr"],"products":["CO","[Br-]"],"conditions":"SN2","arrows":[[[0,0],[1,0]],[[1,0,1],[1,1]]]} : reaction with curly arrows ([mol, atom] or [mol, a, b] bond -> [mol, atom]); atom balance checked
- {"family":"energy","levels":[0,90,-40],"names":["R","TS","P"]} : energy profile, Ea and ΔH computed (kJ/mol)
- {"family":"boxes","Z":24} : orbital box diagram by aufbau / Hund / Pauli (Cr, Cu exceptions); {"family":"mo","Z":8} : MO diagram of X₂, bond order + magnetism
- {"family":"trend","elements":["Li","Na","K"],"values":[520,496,419],"property":"IE₁ (kJ/mol)"} : periodic-trend bars of the card's values
- {"family":"unitcell","type":"sc"|"bcc"|"fcc"} : cubic cell, Z and packing efficiency computed
- {"family":"titration","Ca":0.1,"Va":25,"Cb":0.1,"Ka":1.8e-5} : pH curve computed (omit Ka for a strong acid), equivalence marked
- {"family":"cell","anode":"Zn","cathode":"Cu","E_anode":-0.76,"E_cathode":0.34} : galvanic cell, electron flow, E°cell computed
- {"family":"colligative","Kb":0.52,"m":1} : vapour pressure of solvent vs solution, ΔTb = Kb·m
- {"family":"apparatus","kind":"burette"|"electrolysis","initial":2.5,"final":27.3} : burette reading and titre, or an electrolysis cell
- {"family":"particles","kinds":["solid","liquid","gas"]|["element","compound","mixture"]} : particle boxes (states of matter / classification)
- {"family":"composition","compounds":[{"name":"CO","parts":[["C",12],["O",16]]},{"name":"CO₂","parts":[["C",12],["O",32]]}]} : mass % bars by code; 2+ compounds -> multiple-proportions ratio
- {"family":"limiting","A":["H₂",2,5],"B":["O₂",1,2]} : [name, coefficient, moles available]; limiting reagent and excess left computed
- {"family":"molemap","mass":36,"M":18} : mass ÷ M -> moles × Nₐ -> particles, × 22.7 L -> volume, computed
- {"family":"graph"} also draws: F-x with the work area shaded, spring PE ½kx², power vs time, potential / field vs r (−GM/r, GM/r²), stress-strain with labelled points (proportional limit, yield, fracture)
GEOMETRY RULE (code-checked): every number in a spec is the card's own - a vector's "mag" is its magnitude from the example (the code draws all vectors to one scale) and its "deg" one of the card's angles; a graph curve plots the card's own equation with the card's numbers (F = −kx falls below the axis); template parameters (u, angle, masses, forces, Y, ν, ...) are the example's; a body the card says is at rest is drawn at rest; τ, α, ω, L are never straight force arrows (torque / angmom / rollslip); an ellipse card draws the orbit; a circular-motion card draws its circle.
- {"family":"flow","steps":["...", "..."]} | {"family":"compare","cols":["A","B"],"rows":[["..","..."]]} | {"family":"cycle","steps":[..]}
  | {"family":"tree","root":"..","children":[{"label":"..","children":[".."]}]} | {"family":"timeline","events":[{"t":"1687","label":".."}]}
  | {"family":"venn","a_title":"..","b_title":"..","a":"..","both":"..","b":".."}
- {"family":"circuit","layout":"loop"|"wheatstone"|"potentiometer","elements":[{"type":"cell"|"battery"|"resistor"|"rheostat"|"capacitor"|
   "inductor"|"switch"|"ammeter"|"voltmeter"|"galvanometer"|"bulb","label":"R₁","side":"top"|"right"|"bottom"|"left","reverse":bool,"closed":bool}],
   "meters":[{"type":"voltmeter","across":1,"label":"V"}],"arms":["P","Q","R","S"],"l":0.55}  (current arrows from the cell's + terminal, by code)
   "loop" = ONE series loop only. Parallel: {"layout":"parallel","branches":[[elements of branch 1],[branch 2],...],"external":[elements of
   the outside path, e.g. the load R],"labels":["I₁","I₂"]} (cells or resistors in parallel, parallel cells with a load). Junction rule:
   {"layout":"junction","currents":[{"label":"I₁","dir":"in"|"out","angle":180 (deg, 0 = right, 90 = up)}]}. Loop rule / two meshes:
   {"layout":"two_loop","branches":[[left branch],[middle],[right]],"dirs":["up"|"down",..],"labels":[..]}.
   Meter bridge: {"layout":"meter_bridge","R":"R = 2 Ω","S":"S","l":40}  (l = balance length in cm from end A; R/S = l/(100 − l)).
- {"family":"drift","field":"right"|"left","electrons":6,"ions":true,"label":"v_d","current":true}  (free electrons in a conductor: thermal
   zig-zags, drift v_d opposite to E, current I along E - drift speed, mobility, I = n e A v_d, resistivity, heating, charge carriers)
- {"family":"optics","element":"convex_lens"|"concave_lens"|"concave_mirror"|"convex_mirror"|"plane_mirror"|"prism","u":3 (object distance in f),
   "h":1,"i":45,"n":1.5}  (principal rays and the image from the lens / mirror formula, by code)
- {"family":"wave","kind":"sine"|"standing"|"superposition"|"wavefront","cycles":2,"harmonic":3,"ratio":1.5,"phase":0,"shape":"plane"|"spherical","travel":"right"}
- {"family":"field","kind":"charges"|"wire"|"solenoid","charges":[{"q":1,"x":0.35,"y":0.5},{"q":-1,"x":0.65,"y":0.5}],"equipotentials":true,
   "current":"out"|"in","front":"up"|"down"}  (field lines + to −, B by the right-hand rule, by code)
- {"family":"pv","states":[{"label":"A","V":1,"P":4},...],"processes":["isothermal"|"adiabatic"|"isobaric"|"isochoric", ...],"gamma":1.4}
   (states must obey each law; a closed cycle shades the work and signs it)
- {"family":"sigfig","value":"0.002308","title":".."} (digit tiles; significant figures counted by code) | {"family":"rounding","value":"2.746","keep":2}
  | {"family":"magnitude","a":4.7,"b":3} | {"family":"vernier","reading_mm":23.4} | {"family":"screw_gauge","reading_mm":3.27,"pitch":0.5,"divisions":50}
  | {"family":"parallax","baseline":"b","distance":"D","object":"star"} | {"family":"meniscus","liquid":"water"|"mercury","start":40,"step":2}
  | {"family":"error_bars","values":[2.63,2.56,2.42],"unit":"s"} | {"family":"dims","terms":[{"name":"v","L":1,"T":-1},{"name":"a t","L":1,"T":-1}]}
- {"family":"modern","kind":"photoelectric_ke"|"photoelectric_iv"|"decay"|"decay_chain","start":{"A":238,"Z":92},"steps":["alpha","beta-"]}
- {"family":"motional","B":0.5,"l":0.2,"v":4,"field":"in"|"out","R":2} : rod on rails in B; ε = Blv, I and its direction by code
- {"family":"faraday","pole":"N"|"S","motion":"toward"|"away"} : magnet and coil; Lenz's law (near face, current sense) by code
- {"family":"flux","B":0.5,"A":0.02,"theta":30,"N":1} : uniform B through a loop whose normal makes θ with B; Φ = NBA cos θ by code
- {"family":"generator","N":100,"B":0.1,"A":0.01,"omega":314} : AC generator coil between poles; ε = NBAω sin ωt, ε₀ by code
- {"family":"coils","kind":"self"|"mutual","L":0.2,"M":0.1,"dIdt":5} : self / mutual inductance coils; |ε| = L dI/dt (M dI₁/dt) by code
- {"family":"phasor","VR":3,"VL":6,"VC":2} : series LCR phasors to scale; V and φ by code (VL or VC 0 for RL / RC) | {"family":"phasor","kind":"rotating","Vm":311,"angle":60} : rotating phasor and its sine projection
- {"family":"photons","lambda_nm":500,"P_W":1} : light as photons; E, p and photons per second by code | {"family":"rutherford"} : α scattering vs impact parameter
- {"family":"acpower","kind":"waves"|"triangle","Vm":10,"Im":2,"phi":60} : v, i, p = vi and average P = ½VmIm cos φ (or the power triangle S, P, Q, cos φ) by code
- {"family":"reactance","kind":"xl"|"xc"|"z"|"resonance","L":0.1,"C":0.0001,"R":10,"XL":40,"XC":10,"f_max":100} : X_L ∝ f, X_C ∝ 1/f, impedance triangle Z, or resonance curve (ω₀, Q) by code
- {"family":"displacement","surfaces":true} : charging capacitor; conduction current i_c, displacement current i_d between the plates, Amperian surfaces S1 / S2
- {"family":"antenna","f_label":"radio"} : oscillating charges (dipole antenna) radiating EM waves at c
- {"family":"lattice2d","kind":"intrinsic"|"n"|"p"|"n_schematic"|"p_schematic","dopant":"P"} : Si bond lattice, electron-hole pair, donor / acceptor, carrier schematics
- {"family":"photocell","mode":"accelerating"|"retarding","V":2} : photoelectric apparatus (emitter, collector, battery, μA)
- {"family":"workfn","lambda_nm":400,"phi_eV":2.0} (or "E_eV") : hν vs work function; K_max = hν − φ₀ and V₀ by code
- {"family":"nucleus","A":12,"Z":6,"symbol":"C"} : protons / neutrons, R = R₀A^(1/3) by code
- {"family":"massdefect","Z":8,"A":16,"M_u":15.99492} : mass defect and binding energy (×931.5 MeV) by code
- {"family":"nreaction","lhs":["235/92 U","1/0 n"],"rhs":["141/56 Ba","92/36 Kr","3 1/0 n"],"Q_MeV":200} : reaction with A, Z conservation checked by code
- {"family":"bohr","ni":3,"nf":2,"Z":1} : Bohr orbits r ∝ n²/Z, photon energy and λ of the jump by code (omit ni/nf: orbits with r_n, E_n only)
- {"family":"lc","kind":"qt"|"energy","L":0.01,"C":0.000001,"R":0,"Q0":0.0001} : LC oscillation q(t) (damped when R > 0) or U_E / U_B exchange; ω₀ = 1/√(LC) by code
- {"family":"rms","I0":2} : AC current vs the DC of equal heating; I_rms = I₀/√2 by code
- {"family":"refraction","kind":"snell"|"tir"|"slab"|"depth","n1":1.0,"n2":1.5,"i":40,"n":1.33,"depth":12} : Snell's law (r by code), total internal reflection past the critical angle, slab lateral shift, apparent depth
- {"family":"mirrorrays","mirror":"concave"|"convex","kind":"parallel"|"normal","f":15} : pole P, focus F, centre C; parallel rays through / from F
- {"family":"ptable","highlight":"metals"|"nonmetals"|"metalloids"|"noble"|"s"|"p"|"d"|"f"|"period:4"|"group:17"} or {"family":"ptable","elements":["N","O","F"]} : shaded region / elements
- {"family":"isoelectronic","species":["N³⁻","O²⁻","F⁻","Na⁺","Mg²⁺","Al³⁺"]} : 10-electron species, radius vs Z (NCERT radii)
- {"family":"oxides","oxide":"Al2O3"} : period-3 oxides basic → amphoteric → acidic | {"family":"mendeleev","element":"eka-aluminium"|"eka-silicon"} : predicted vs observed
- {"family":"lewisdot","elements":["Li","C","N","O"]} : Lewis symbols, kernel + valence dots by code (Z ≤ 20)
- {"family":"mooverlap"} : ψA + ψB bonding vs ψA − ψB antibonding along the axis (node midway)
- {"family":"concunits","solute_g":10,"solute_M":58.5,"solvent_g":90,"solvent_M":18,"density":1.05} : mass %, x, molality, molarity, ppm by code
- {"family":"vplower","p0":23.8,"x2":0.02,"w2":10,"w1":90,"M1":18} : relative lowering = x₂, M₂ by code | {"family":"vpcurves","molality":1,"Kb":0.52,"Kf":1.86,"i":1} : ΔTb, ΔTf
- {"family":"vanthoff","kind":"dissociation"|"association","n":2,"alpha":1,"solute":"NaCl"} : van't Hoff factor i | {"family":"tonicity","kind":"hypotonic"|"isotonic"|"hypertonic"} : cells and osmosis
- {"family":"revosmosis","pi_bar":25,"P_bar":40} : reverse osmosis (P > π)
- {"family":"werner","metal":"Co","ligands":[{"L":"NH3","n":5},{"L":"Cl","n":1}],"counter":{"Cl":2}} : entity vs counter ions, CN, ox. state, mol AgCl, ions (code)
- {"family":"cname","metal":"Fe","ligands":[{"L":"CN","n":6}],"counter":{"K":4}} : IUPAC name + charge balance built by code (L: NH3 H2O CO NO Cl Br F I CN OH NO2 ONO SCN NCS C2O4 en EDTA py PPh3)
- {"family":"geometry","geometry":"octahedral"|"tetrahedral"|"square planar"|"linear","metal":"Ni","d":8,"ligand":"CN","strong_field":true} : VBT hybrid, 3d boxes, unpaired, μ
- {"family":"isomers","kind":"cis-trans"|"fac-mer"|"optical"|"ionisation"|"linkage"|"hydrate"|"coordination","geometry":"square planar"|"octahedral","metal":"Pt","a":"NH3","b":"Cl"}
- {"family":"spectro","ligands":["H₂O","CN⁻"]} : spectrochemical series, the card's ligands ranked | {"family":"stability","logK":[4.0,3.3,2.7]} : stepwise K vs log β
- {"family":"synergic","metal":"Ni"} : σ donation + π back-bonding in carbonyls | {"family":"chromate"} : CrO₄²⁻ ⇌ Cr₂O₇²⁻ structures | {"family":"oxidant","agent":"KMnO4"|"K2Cr2O7"} : product and e⁻ by medium
- {"family":"dtrend","property":"radius"|"ie1"|"atomisation"|"e0"|"e0_32"|"oxstates","highlight":["Mn"]} : 3d-series NCERT data | {"family":"dconfig","element":"Cr","charge":0} : [Ar]3dⁿ4sᵐ boxes, Cr/Cu, μ
- {"family":"lnan"} : lanthanoid vs actinoid oxidation states
- {"family":"curly","mech":"SN1"|"SN2"|"E1"|"E2","nu":"OH⁻","lg":"Br","groups":["H","H","CH3"]} : curly-arrow mechanism, Walden inversion, rate law | {"family":"walden"}
- {"family":"orderbar","dataset":"dipole_ch3x"|"bond_cx"|"bondlen_cx"|"bp_ch3x"|"density_cl"|"carbocation"|"leaving"|"hx_alcohol"} : NCERT order bars | {"family":"arylres","x":"Cl"} : aryl halide resonance
- {"family":"ratelaw","species":[["HI",2,"r"],["H₂",1,"p"],["I₂",1,"p"]],"known":"HI","value":1e-3} : rate in terms of every species
- {"family":"initrates","rows":[[0.1,0.1,2e-3],[0.2,0.1,4e-3],[0.1,0.2,8e-3]],"a":"A","b":"B"} : orders, k, units from initial rates | {"family":"kunits","order":2}
- {"family":"intrate","order":0|1,"k":0.05,"R0":1} : integrated plot + t½ | {"family":"ratetangent","k":0.02,"t":40,"t1":20,"t2":80} : instantaneous (tangent) vs average rate
- {"family":"mbdist","Ea_kJ":50,"T1":298,"T2":308} : fraction above Ea | {"family":"orient"} : collision orientation, rate = P·Z·e^(−Ea/RT)
- {"family":"imagerays","element":"convex_lens"|"concave_lens"|"concave_mirror"|"convex_mirror","f":10,"u":30,"h":2} : image for THIS object distance (cm, magnitudes); v, m, nature by code
- {"family":"prism","A":60,"n":1.5,"i":null} : ray through a prism; δ and δm by code (omit i: minimum deviation) | {"family":"scope","kind":"microscope"|"telescope","fo":1,"fe":2.5,"L":15,"D":25,"image":"infinity"|"near"} : magnification by code
- {"family":"sphref","n1":1,"n2":1.5,"R":20,"u":30} : refraction at a spherical surface, n₂/v − n₁/u = (n₂ − n₁)/R, v by code
- {"family":"huygens","kind":"plane"|"spherical"|"refraction","n1":1,"n2":1.5,"i":40,"lambda_nm":600} : wavefronts + wavelets; r and λ₂ by code | {"family":"brewster","n":1.5} : i_B = tan⁻¹ n, polarised reflection
- {"family":"lenz","pole":"N"|"S","motion":"toward"|"away"} : induced face + current sense by code | {"family":"eddy","slotted":false} : eddy currents / damping | {"family":"lrcurve","mode":"growth"|"decay","L":0.5,"R":10,"E":5} : τ = L/R, I(τ) by code
- {"family":"hseries","series":"lyman"|"balmer"|"paschen"|"brackett"|"pfund","from":[3,4,5]} : H spectral series, ΔE (eV) and λ (nm) by code
- {"family":"decaychain","A":238,"Z":92,"steps":["a","b-","b-","a"]} : daughters + α/β counts by code | {"family":"nzplot","mark":[[6,8,"C-14","b-"]]} : N–Z stability belt with the nuclide placed by code (4th item: its decay mode from the card)
- {"family":"fission","kind":"fission"|"fusion"} : n + U-235 → Ba-141 + Kr-92 + 3n or H-2 + H-3 → He-4 + n; Δm and Q from atomic masses by code
- {"family":"dirangles","dr":[2,3,6],"reverse":false} : direction cosines l, m, n and angles α, β, γ from DRs by code (reverse: opposite line) | {"family":"dr2pt","P":[1,0,1],"Q":[3,4,3]} : segment PQ in space, DRs, PQ, DCs by code
- {"family":"vecalg","kind":"add"|"sub"|"scale"|"equal"|"collinear"|"zero"|"loop"|"magnitude","a":[2,-1,3],"b":[1,4,-2],"lambda":2,"A":[0,0,0],"B":[3,1,2],"C":[1,4,-1]} : î ĵ k̂ component table + result by code
- {"family":"incline","kind":"slope"|"perp"|"vertical"|"horizontal","m":-1.5} or {"theta":120} : inclination θ and slope m = tan θ by code | {"family":"shiftorigin","h":2,"k":1,"P":[5,4]} : X = x − h, Y = y − k
- {"family":"centroid","pts":[[0,0],[6,0],[3,6]]} : medians + G by code | {"family":"rates","shape":"circle"|"square"|"cube"|"sphere"|"rectangle","x":5,"dxdt":2,"y":3,"dydt":-1} : related rates by the chain rule, values by code
- {"family":"vec2d","kind":"sum"|"components"|"dot"|"cross","a":[3,1],"b":[1,2]} | {"family":"vec3d","kind":"point"|"line"|"skew","p":[2,3,2],"a1":[0,0,1],"b1":[1,1,0],"a2":[1,0,3],"b2":[0,1,-1]}
- {"family":"mapping","A":[1,2,3],"B":["a","b","c"],"pairs":[[1,"a"],[2,"b"],[3,"c"]]} : function type by code | {"family":"venn2","op":"union"|"intersection"|"difference"|"complement"|"symmetric","nA":20,"nB":15,"nAB":5,"nU":50}
- {"family":"pascal","n":5,"r":2} | {"family":"piecewise","left":"x**2","right":"2*x - 1","a":1,"at":null} : continuity / differentiability | {"family":"limit","f":"(x**2 - 1)/(x - 1)","a":1}
- {"family":"extrema","coeffs":[1,0,-3,0]} : increasing / decreasing, local max / min | {"family":"slopefield","f":"x+y"|"y"|"-x/y"|"x"|"-y"|"x*y"|"y/x","x0":0,"y0":1}
- {"family":"invtrig","fn":"asin"|"acos"|"atan","x":0.5} : principal branch | {"family":"detarea","pts":[[1,0],[6,0],[4,3]]} : ½|det| area
- {"family":"she"} : standard hydrogen electrode | {"family":"condcell","l_cm":1,"A_cm2":1.25,"R_ohm":1500,"c":0.01} : G* = l/A, κ, Λm by code
- {"family":"kohlrausch","ions":[["H⁺",1],["CH₃COO⁻",1]],"lambda_m":48.15} : Λ°m from NCERT λ°, α = Λm/Λ°m | {"family":"faradaylaw","I":2,"t_s":965,"metals":[["Cu",2,63.5],["Ag",1,108]]} : Q = It, masses
- {"family":"electrolysis","electrolyte":"NaCl(aq)"|"NaCl(l)"|"H2SO4(dil)"|"H2SO4(conc)"|"CuSO4(Cu)"|"AgNO3(Ag)"} : electrode reactions and products
- {"family":"battery","kind":"dry cell"|"mercury cell"|"lead storage"|"fuel cell"} : anode / cathode reactions | {"family":"dgcell","n":2,"E0":1.10} : ΔrG° = −nFE°
- {"family":"ratecurve","order":0|1|2,"R0":1,"k":0.1} : [R] vs t + its straight-line plot, t½ by code | {"family":"arrhenius","points":[[300,1e-3],[310,2e-3]]} : ln k vs 1/T, Ea by code
- {"family":"magmoment","ion":"Fe³⁺","d":5} : unpaired d electrons, μ = √(n(n+2)) BM | {"family":"cft","d":6,"geometry":"octahedral"|"tetrahedral","strong_field":true} : splitting, filling, CFSE
- {"family":"lanthanoid"} : Ln³⁺ radii La → Lu | {"family":"snmech","mech":"SN1"|"SN2"|"both"} : SN1 vs SN2 energy profiles
- {"family":"fplot","f":"x**2 - 3*x + 2","x":[-2,5]} : y = f(x) (+ − * / ** sin cos tan exp log sqrt abs pi e), roots found by code; "f" may be a list of up to 3
- {"family":"conic","kind":"parabola"|"ellipse"|"hyperbola"|"circle","a":3,"b":2} : standard conic, foci / directrix / e / latus rectum by code
- {"family":"tangent","f":"x**3","x0":1,"normal":true} : tangent (and normal) at x₀, slope by code | {"family":"area","f":"x","g":"x**2","a":0,"b":1} : shaded area, integral by code
- {"family":"unitcircle","deg":150} : unit circle, cos / sin / tan and quadrant signs | {"family":"trigplot","fn":"sin"|"cos"|"tan","A":2,"B":2,"C":0} : amplitude, period
- {"family":"numline","intervals":[[-2,3,"[)"]],"inequality":"−2 ≤ x < 3"} : interval on a number line ("-inf"/"inf" allowed)
- {"family":"ptree","first":[["A",0.4],["B",0.6]],"second":[[["D",0.1],["N",0.9]],[["D",0.2],["N",0.8]]],"event":"D"} : probability tree, total probability by code
- {"family":"perm","n":5,"r":3} : slots, nPr and nCr by code | {"family":"matrix","M":[[2,1],[1,3]]} : 2×2 matrix maps the unit square, det = area factor
- {"family":"argand","a":3,"b":4,"conjugate":true} : z on the Argand plane, |z| and arg z | {"family":"stats","data":[2,4,4,5,7]} : bar chart, mean / median / mode / σ
- {"family":"seq","kind":"AP"|"GP","a":2,"d":3,"n":8} : terms, nth term and Sₙ | {"family":"line2d","lines":[[1,1],[-0.5,4]],"point":[2,0]} : lines y = mx + c, intersection, angle, distance
- {"family":"punnett","p1":"AaBb","p2":"AaBb"} : Punnett square, genotype / phenotype ratios by code | {"family":"pedigree","gens":[[["M",0],["F",0]],[["M",1],["F",0]]]} : pedigree chart
- {"family":"bcell","kind":"animal"|"plant","highlight":"mitochondrion"} : schematic cell with organelles | {"family":"mitosis","stage":"metaphase"} : mitosis stages
- {"family":"dnapair","seq":"ATGCGTAC"} : complementary strand, %GC, H-bonds | {"family":"pyramid","E0":10000} : energy pyramid, 10 % law
- {"family":"popgrowth","N0":10,"r":0.5,"K":500,"t":20} : exponential vs logistic growth | {"family":"hardy","q2":0.16} : Hardy–Weinberg p², 2pq, q²
- {"family":"dominance","kind":"incomplete"|"codominance"} : F₂ square, 1:2:1 by code | {"family":"abo","p1":"IAi","p2":"IBi"} : ABO cross, children's groups by code | {"family":"sexdet","kind":"XY"|"XO"|"ZW"|"haplodiploid"} : sex-determination scheme, ratio by code
- {"family":"repfork"} : replication fork, leading / lagging (Okazaki) strands | {"family":"dogma","coding":"ATGTTTGGCTAA","reverse":false} : DNA → mRNA → protein, codons read by code | {"family":"lacoperon","lactose":true|false} : lac operon on / off
- {"family":"cellcycle","hours":{"G1":11,"S":8,"G2":4,"M":1}} : cell-cycle wheel, phase shares by code | {"family":"divstrip","division":"mitosis"|"meiosis","n2":4} : stage strip with chromosome number + C value by code
- {"family":"foodchain","chain":["Grass","Grasshopper","Frog","Snake","Hawk"],"E0":10000} or {"kind":"number","counts":[1,2000,100,5]} : 10 % law energies / pyramid of numbers (upright / inverted) by code
- {"family":"heart","highlight":"LV"} : 4 chambers, valves, double circulation | {"family":"ecg","hr":72} : P-QRS-T, R-R = 60/HR by code | {"family":"nephron","highlight":"pct"} : what happens at each part
- {"family":"actionpot","rest":-70,"threshold":-55,"peak":30} : action potential, Na⁺ in / K⁺ out | {"family":"synapse"} : chemical synapse, 5 steps | {"family":"sarcomere","L":2.5,"A":1.6,"H":0.5,"Lc":2.0} : relaxed vs contracted, A / I / H by code
- {"family":"alveolus"} : NCERT pO₂ / pCO₂, gradients by code | {"family":"o2curve","p50":32} : O₂-Hb curve + shift, saturations by code | {"family":"zscheme","kind":"noncyclic"|"cyclic"} : Z-scheme / cyclic photophosphorylation
- {"family":"calvin","co2":6} : Calvin cycle, ATP / NADPH by code | {"family":"resp","nadh":3,"fadh":2} : respiration ATP tally per glucose by code | {"family":"menstrual","days":28} : hormones + phases, ovulation day by code
- {"family":"embryosac","highlight":"egg"} : 7 cells 8 nuclei | {"family":"digestive","highlight":"pepsin"} : tract with the enzyme at each site | {"family":"eye","highlight":"fovea"} | {"family":"ear","highlight":"cochlea"} | {"family":"stomata"} : open / closed guard cells
- {"family":"dblfert"} : syngamy 2n + triple fusion 3n | {"family":"ncycle","highlight":"Nitrobacter"} : nitrogen cycle with the organisms | {"family":"gel","lanes":{"Ladder":[5000,1000],"Mother":[3000],"Child":[3000,2000],"Father":[2000]}} : DNA fingerprint bands by size
- {"family":"pcr","cycles":30,"start":1} : PCR steps, copies N₀·2ⁿ by code | {"family":"rdna","highlight":"Ligate"} : cut-ligate-transform-select | {"family":"antibody"} : H₂L₂ Y, antigen-binding sites
- {"family":"neuron","myelinated":true,"highlight":"ranvier"} : neuron parts, saltatory | {"family":"restmem","na":3,"k":2} : resting membrane ions + Na⁺/K⁺ pump | {"family":"brain","highlight":"medulla"} : fore / mid / hind brain parts | {"family":"reflexarc"} : receptor → afferent → cord → efferent → effector
- {"family":"resptract","highlight":"Larynx"} : airway, conducting vs exchange part | {"family":"breathmech","tv":500,"rate":12} : inspiration vs expiration, minute volume by code | {"family":"lungvol","TV":500,"IRV":2750,"ERV":1050,"RV":1150} : spirogram, capacities by code | {"family":"gastrans"} : O₂ / CO₂ transport shares + carbonic anhydrase | {"family":"diffmem"} : 3-layer diffusion membrane
- {"family":"kidney","highlight":"cortex"} : kidney L.S. + excretory path | {"family":"countercurrent","cortex":300,"inner":1200} : Henle loop + vasa recta gradient | {"family":"raas","highlight":"Renin"} : renin-angiotensin-aldosterone, ADH, ANF | {"family":"gfr","gfr":125,"reabsorbed":99} : filtrate / urine per day by code
- {"family":"skeleton","highlight":"axial"} : 80 + 126 = 206 by code | {"family":"joints","highlight":"Hinge"} : fibrous / cartilaginous / synovial types | {"family":"musclehier"} : muscle → fascicle → fibre → myofibril → sarcomere | {"family":"crossbridge"} : Ca²⁺-troponin, cross-bridge cycle
- {"family":"chloroplast","highlight":"stroma"} | {"family":"c4"} : Hatch-Slack + Kranz | {"family":"photoresp"} : RuBisCO oxygenation | {"family":"chemiosmosis"} : thylakoid H⁺ gradient + ATP synthase | {"family":"spectrum"} : absorption vs action spectrum
- {"family":"glycolysis"} : EMP steps, net ATP / NADH by code | {"family":"krebs","turns":2} : TCA, CO₂ / NADH / FADH₂ / ATP by code | {"family":"ets","nadh":10,"fadh":2} : complexes I-V, ATP by code | {"family":"rq","substrates":["carbohydrate","fat"]} : RQ by code | {"family":"ferment"} : aerobic vs alcoholic vs lactic
- {"family":"enzyme","kind":"mm"|"temp"|"ph","km":2,"vmax":1} : Michaelis-Menten (Km at Vmax/2, competitive inhibitor) or temperature / pH optimum | {"family":"protein4","highlight":"Secondary"} : 1°-4° protein structure
- {"family":"gameto","diploid":46} : spermatogenesis vs oogenesis, ploidy + yields by code | {"family":"malerep","highlight":"Epididymis"} | {"family":"femalerep","highlight":"ampulla"} | {"family":"sperm","highlight":"acrosome"}
- {"family":"plasmid","site":"BamHI"} : pBR322, insertional inactivation by code | {"family":"bioreactor"} : stirred tank | {"family":"insulin"} : A 21 + B 30, disulfides | {"family":"selection","kind":"disruptive"} : stabilising / directional / disruptive
- {"family":"fluidmosaic"} : membrane model | {"family":"axoneme"} : 9 + 2 | {"family":"procyte"} : prokaryotic vs eukaryotic cell
- {"family":"filaments"} : actin / tropomyosin / troponin + meromyosin HMM / LMM | {"family":"ribcage"} : true 1-7, false 8-10, floating 11-12 | {"family":"muscletypes","highlight":"Cardiac"} : skeletal / visceral / cardiac + red vs white fibres
- {"family":"belljar"} : Priestley candle / mouse ± mint | {"family":"halfleaf"} : starch tests: CO₂ (KOH half-leaf), light (black paper), chlorophyll (variegated) | {"family":"chromato"} : leaf-pigment chromatogram, Rf
- {"family":"restriction","site":"GAATTC","cut":1,"enzyme":"EcoRI"} : palindrome, cut, sticky ends by code | {"family":"competent"} : Ca²⁺ + heat shock | {"family":"downstream"} | {"family":"bttoxin"} | {"family":"rnai"} | {"family":"genetherapy"} : ADA | {"family":"elisa"}
- {"family":"miller"} : Miller 1953 apparatus | {"family":"homology"} : homologous vs analogous forelimbs | {"family":"melanism","dark_before":10,"dark_after":90} : peppered moth | {"family":"hominid"} : brain capacities
- {"family":"mito"} | {"family":"endomem"} : ER → Golgi → lysosome route | {"family":"nucleus"} | {"family":"centromere","highlight":"acrocentric"} : 4 types by arm ratio | {"family":"ribosome"} : 70S / 80S subunits
- {"family":"nitrowaste","highlight":"Urea"} : ammonia / urea / uric acid | {"family":"dialysis"} : artificial kidney | {"family":"amphibolic"} : fats / proteins entry points | {"family":"acidsol"} : TCA filtrate vs retentate | {"family":"polysacch"} : cellulose / starch / glycogen | {"family":"nucleotide"} : nucleoside vs nucleotide
- {"family":"semtubule"} : seminiferous tubule layers, Sertoli, Leydig | {"family":"follicle","highlight":"Graafian"} : primary → Graafian → corpus luteum | {"family":"mammary"} : milk route | {"family":"fertilise"} : zona → zygote → blastocyst → implantation | {"family":"placenta"} : villi, cord, hormones | {"family":"gonadaxis"} : GnRH → LH / FSH → Leydig / Sertoli
- {"family":"dnacontent","diploid":46} : C value + chromosome number through S / mitosis / meiosis by code | {"family":"prophase1","highlight":"Pachytene"} : 5 sub-stages | {"family":"cytokinesis"} : furrow vs cell plate
- {"family":"basicity","amines":["(C₂H₅)₂NH","(C₂H₅)₃N","C₂H₅NH₂","NH₃","C₆H₅NH₂"]} : NCERT pKb bars, basicity order by code | {"family":"diazo","reagent":"CuCN"} : diazotisation + Sandmeyer / coupling branches | {"family":"hinsberg","amine":"1"|"2"|"3"} : Hinsberg test
- {"family":"grouptrend","property":"radius"|"IE1"|"EN"|"egain"|"bde"|"angle"|"hbp","group":"15"|"16"|"17"|"18"} : NCERT group-trend bars, anomaly by code | {"family":"oxoacid","acid":"H₃PO₃"} : structure, basicity, O.S. by code (P, S, Cl, N oxoacids)
- {"family":"vsepr","bp":5,"lp":1,"A":"Br","X":"F","formula":"BrF₅"} : interhalogens / xenon fluorides too (ClF₃ T-shaped, BrF₅ square pyramidal, IF₇ pentagonal bipyramidal, XeF₄ square planar)
- {"family":"onchange","reactants":["Zn","Cu²⁺"],"products":["Zn²⁺","Cu"]} : O.N. above each species, oxidised / reduced / disproportionation / not redox by code
- {"family":"oxnum","formula":"Cr₂O₇²⁻","charge":-2} : oxidation number of every element by the NCERT rules, arithmetic shown
- {"family":"ctable","title":"Group 15 hydrides","columns":["Hydride","Bond angle","b.p. / K"],"rows":[["NH₃","107.8°","238.5"],["PH₃","93.6°","185.5"]],"mark":"max"} : a comparison table drawn as a figure (2-5 columns, 2-6 rows, the card's own values; mark max|min outlines that cell per column)
- {"family":"epyramid","kind":"number","levels":["Grass","Grasshopper","Frog","Snake"],"values":[5842424,354904,708,1],"unit":"individuals"} : pyramid of number / biomass / energy from the card's values, producers first; upright or inverted by the data (energy only upright)
- {"family":"biocycle","cycle":"carbon","highlight":"photosynthesis"} : the NCERT carbon or phosphorus cycle (fixed reservoirs and processes); highlight one process
- {"family":"floral","formula":"⊕ ⚥ K(5) C(5) A5 G(2)","symmetry":"actinomorphic","sex":"bisexual","epipetalous":true,"ovary":"superior","placentation":"axile","family_name":"Solanaceae"} : floral diagram + the formula decoded, from the card's OWN formula (whorl counts, fusion, epipetaly, ovary position)
- {"family":"inflor","type":"racemose|cymose|both"} : inflorescence - racemose (axis grows on, acropetal) vs cymose (axis ends in a flower, basipetal)
- {"family":"aestiv","type":"valvate|twisted|imbricate|vexillary|all","example":"Calotropis"} : aestivation, petal overlaps drawn by rule, NCERT examples
- {"family":"placent","type":"marginal|axile|parietal|free central|basal|all"} : placentation sections with NCERT examples
- {"family":"phyllo","type":"alternate|opposite|whorled|all"} : phyllotaxy schematics ; {"family":"venation","type":"reticulate|parallel|both"} : leaf venation
- {"family":"pollitree","highlight":"geitonogamy"} : pollination types (autogamy / geitonogamy / xenogamy) and agents
- {"family":"altgen","pattern":"haplontic|diplontic|haplo-diplontic","example":"Spirogyra"} : life-cycle pattern (alternation of generations), dominant phase marked
- {"family":"cctime","phases":[["G1",11],["S",8],["G2",4],["M",1]],"highlight":"S"} : cell-cycle timeline, bar lengths = the card's hours, interphase by code
- {"family":"haxis","axis":"thyroid|adrenal|gonad_male|gonad_female|growth","highlight":"TSH"} : hypothalamus -> pituitary -> gland axis with negative feedback
- {"family":"eseries","couples":["Zn²⁺/Zn","Cu²⁺/Cu"]} : electrochemical series (NCERT E°), cathode / anode and E°cell by code
- {"family":"halfrxn","ox":["Zn","Zn²⁺",2],"red":["Cu²⁺","Cu",2]} : oxidation / reduction half-reactions balanced by electrons
- {"family":"inductive","group":"Cl","effect":"-I"|"+I"} : inductive effect along a chain | {"family":"cstab","kind":"carbocation"|"radical"|"carbanion"} : 1°/2°/3° stability, α-H
- {"family":"cleave","A":"C","B":"Cl"} : homolytic vs heterolytic cleavage | {"family":"newman","phi":60} : ethane Newman projection + torsional energy curve
- {"family":"alkanebp","kind":"chain"|"branching"} : n-alkane / pentane-isomer boiling points (NCERT)
- {"family":"raoult","pA0":100,"pB0":40,"deviation":"ideal"|"positive"|"negative"} : vapour pressure vs x_A | {"family":"henry","KH":[1,3]} : p = K_H x
- {"family":"osmosis","C":0.1,"T":298} : osmosis U-tube, π = CRT by code | {"family":"molarcond"} : Λm vs √c, strong vs weak electrolyte
- {"family":"nernst","E0":1.10,"n":2,"Q":0.01} : E = E° − (0.059/n) log Q, the card's Q marked
- {"family":"hladder","kind":"combustion"|"atomization"|"solution"|"neutralization"|"ionization"|"formation","reactants":"CH₄(g) + 2O₂(g)","products":"CO₂(g) + 2H₂O(l)","dH":-890} : one-step enthalpy levels
- {"family":"stotal","dH":-92.4,"dS":-198.3,"T":298} : ΔS_total = ΔS_sys − ΔH/T bars, spontaneity by code
- {"family":"gquad","case":"-+"|"--"|"++"|"+-"} : the four ΔH / ΔS sign cases and spontaneity
- {"family":"radii","r_cov":99,"r_vdw":180} : covalent vs van der Waals radius | {"family":"hbond","kind":"HF"|"water"} : hydrogen bonds
- {"family":"fajans"} : polarisation of an anion by small / highly charged cations | {"family":"vseprrep"} : lp–lp > lp–bp > bp–bp, angles CH₄ 109.5°, NH₃ 107°, H₂O 104.5°
- {"family":"bondorder"} : C–C / C=C / C≡C bond order vs length and enthalpy
- {"family":"lewis","molecule":"H2"|"Cl2"|"F2"|"HF"|"HCl"|"H2O"|"NH3"|"CH4"|"CCl4"|"O2"|"N2"|"CO2"|"C2H4"} : electron-dot structure, shared + lone pairs, octets checked
- {"family":"overlap","kind":"s-s"|"s-p"|"p-p"|"pi"|"negative"|"zero"} : orbital overlap with phases; σ / π / no bond
- {"family":"sigmapi","molecule":"C2H6"|"C2H4"|"C2H2"} : σ framework + π lobes, σ / π counts and hybridisation by code
- {"family":"blackbody","T":[3000,4000,5000]} : Planck curves computed, λmax = b/T marked
- {"family":"dgk","K":1e3,"T":298} : ΔG° = −RT ln K, K marked on the line | {"family":"pshift","lhs":[["N₂",1],["H₂",3]],"rhs":[["NH₃",2]],"change":"increase"} : pressure shift by gas moles
- {"family":"catalyst","Ea":120,"Ea_cat":70,"dH":-40} : catalysed vs uncatalysed profiles, same ΔH and K
- {"family":"conjugate","acid":"CH₃COOH","base":"H₂O","conj_base":"CH₃COO⁻","conj_acid":"H₃O⁺"} : Brønsted H⁺ transfer and conjugate pairs
- {"family":"weakacid","Ka":1.8e-5,"C":0.1} : α = √(Ka/C), [H⁺] = √(Ka C), pH | {"family":"kw","pH":3} : pH + pOH = 14, [H₃O⁺][OH⁻] = Kw
- {"family":"qsp","Q":1e-8,"K":1.8e-10} : Qsp vs Ksp → unsaturated / saturated / precipitate
- {"family":"hydrolysis","type":"WA-SB"|"SA-WB"|"WA-WB"|"SA-SB","C":0.1,"pKa":4.76,"pKb":4.75} : salt solution pH by code
- {"family":"statefn","pA":3,"VA":1,"pB":1,"VB":3} : two paths A → B: ΔU same (state function), w differs (path function) by code
- {"family":"firstlaw","q":500,"w":-200,"unit":"J"} : ΔU = q + w with IUPAC signs, arrows in/out by code
- {"family":"dhdu","dU_kJ":-10,"dn_g":-2,"T":298} : ΔH = ΔU + Δn_g RT by code | {"family":"heatcurve","focus":"fusion"|"vaporization"} : heating curve of water, ΔfusH and ΔvapH plateaus
- {"family":"bondenth","broken":{"H-H":1,"Cl-Cl":1},"formed":{"H-Cl":2}} : ΔrH = Σ broken − Σ formed (bonds: H-H C-H O=O C=O O-H Cl-Cl H-Cl N≡N N-H C-C C=C)
- {"family":"entropy","change":"melting of ice"} : S solid < liquid < gas particle pictures; ΔS sign of the change
- {"family":"quantum","n":3,"l":1,"ml":-1,"ms":"+"} : shell / subshell / orbital boxes labelled n, l, mₗ, mₛ; one electron placed
- {"family":"wavepacket","m_kg":9.11e-31,"dx_m":1e-10} : uncertainty, short vs long wave packet and their momentum spreads; Δv by code
- {"family":"radial","orbitals":["1s","2s","2p"]} : computed hydrogen radial probability 4πr²R² (1s…3d), radial nodes n − l − 1
- {"family":"ptrend","property":"IE1"|"radius"|"EN"|"EA","series":"period2"|"period3"|"group1"|"group17"} : NCERT tabulated values as bars
- {"family":"bornhaber","salt":"NaCl","steps":{"sublimation":108,"ionization":496,"½ dissociation":121,"electron gain":-349,"lattice":-788}} : energy ladder, ΔfH by code
- {"family":"lechat","kf":2,"kr":1,"A0":1,"change":"add_A"|"remove_A"|"add_B"|"remove_B"|"K_up"|"K_down","d":0.5} : A ⇌ B disturbed at t₁, curves computed
- {"family":"kenu","phi_eV":[2.3,4.5]} : photoelectric K_max vs ν, slope h, cut-off ν₀ = φ/h by code
- {"family":"buffer","pKa":4.76,"salt":0.2,"acid":0.1} : Henderson equation pH by code | {"family":"ksp","salt":"AgCl","Ksp":1.8e-10,"x":1,"y":1,"common":0.1} : solubility s
- {"family":"kossel","metal":"Mg","nonmetal":"Cl"} : ionic bond by electron transfer, shells, charges and formula by code
- {"family":"dipole","molecule":"H2O"|"NH3"|"NF3"|"CO2"|"BF3"|"CH4"|"CCl4"|"BeCl2"|"HCl"} : bond dipoles added; polar / non-polar by code
- {"family":"kpkc","Kc":0.5,"T":500,"dn":-2} : Kp = Kc (RT)^Δn by code
- {"family":"crt","E":true|false,"kind":"cathode"|"anode"} : discharge tube; cathode rays (bent toward + plate when E) or canal rays
- {"family":"oildrop","multiples":[1,2,3]} : Millikan oil drop, qE = mg balance, charges as whole multiples of e
- {"family":"debroglie","n":4} : Bohr orbit as a standing wave with n wavelengths (2πr = nλ)
- {"family":"orbital","orbital":"s"|"p_x"|"p_y"|"p_z"|"d_xy"|"d_x2-y2"|"d_z2","n":2} : orbital shape, radial / angular nodes by code
- {"family":"aufbau","Z":24} : (n + l) filling order; configuration of Z by code (Cr, Cu exceptions)
- {"family":"ptable","Z":26} : periodic-table blocks; period, group and block of Z by code
- {"family":"vsepr","bp":2,"lp":2,"A":"O","X":"H","formula":"H₂O"} : VSEPR shape and ideal angle from bond / lone pairs by code
- {"family":"hybrid","kind":"sp"|"sp2"|"sp3"|"sp3d"|"sp3d2"} : hybrid orbitals, angle, % s character by code
- {"family":"hess","steps":[-110.5,-283.0],"species":["C + O₂","CO + ½O₂","CO₂"]} : Hess cycle; direct ΔH = sum by code
- {"family":"gibbs","dH":178,"dS":160,"T_max":2000} : ΔG = ΔH − TΔS vs T; crossover T = ΔH/ΔS by code (ΔH kJ/mol, ΔS J/K mol)
- {"family":"systems","highlight":"open"|"closed"|"isolated"} : open / closed / isolated systems
- {"family":"eqconc","kf":2,"kr":1,"A0":1} : [A], [B] approach to equilibrium; K = kf/kr by code
- {"family":"qk","Q":0.5,"K":4} : Q vs K on a log line; net direction by code | {"family":"phscale","H":0.001} : pH scale; pH, pOH of [H⁺] by code
- {"family":"transformer","Np":100,"Ns":500,"Vp":220} : ideal transformer; Vs by code
- {"family":"emwave","cycles":2} : plane EM wave, E and B in phase, ⊥ each other and to c | {"family":"spectrum","highlight":"visible"} : EM spectrum bands
- {"family":"ydse","d_mm":0.5,"D_m":1,"lambda_nm":600} : double slit + fringes; β = λD/d by code
- {"family":"singleslit","a_mm":0.1,"D_m":1,"lambda_nm":500} : single-slit intensity; central width 2λD/a by code
- {"family":"polar","theta":60,"I0":1} : polariser + analyser; Malus I = (I₀/2)cos²θ by code
- {"family":"hlevels","transitions":[[3,2]]} : hydrogen levels E_n = −13.6/n² eV, photon energies and series by code
- {"family":"binding","mark":["56","238"]} : BE per nucleon vs A (NCERT values)
- {"family":"band","kind":"conductor"|"semiconductor"|"insulator","Eg":1.1} | {"family":"pn","bias":"none"|"forward"|"reverse"}
  | {"family":"rectifier","kind":"half"|"full"} : bands, p-n junction depletion layer and bias, rectifier waveforms"""

CARD_DOC = """Each card is JSON with:
- "title": <= 60 characters, a crisp statement (not a question)
- "gist": <= 160 characters, the whole idea in one line
- "core": 60-120 words: the full explanation a top teacher gives in class: the idea, why it holds, when it applies, the standard case
- "formula": a short LaTeX formula (<= 45 characters) or null
- "example": a worked numeric example with real numbers, units and the steps (<= 320 characters), computed exactly
- "shortcut": <= 170 characters, the exam shortcut or rule of thumb
- "insight": <= 170 characters, the deeper reason or an everyday picture
- "trap": <= 140 characters, the real common mistake students make on this idea (required, never null or "None")
- "ncert": "NCERT Physics XI, 4.<section> <section name>"
- "figure": a Figure Kit spec (below)"""

# the bake-off brief: 10 ideas across the chapter, identical for every model
BAKEOFF = [
    ("4.4", "Newton's first law and inertia: no net force means constant velocity"),
    ("4.5", "Newton's second law as F = dp/dt and F = ma"),
    ("4.5", "Impulse: force × time equals the change in momentum (catching a ball)"),
    ("4.6", "Newton's third law: action and reaction act on different bodies"),
    ("4.7", "Conservation of momentum: recoil of a gun"),
    ("4.8", "Equilibrium of a particle under three concurrent forces"),
    ("4.9", "Static, limiting and kinetic friction"),
    ("4.9", "Block on a rough incline and the angle of repose"),
    ("4.10", "Maximum safe speed on a banked road with friction"),
    ("4.11", "Two blocks connected by a string over a pulley (block on a table, one hanging)"),
]


DEPTH = """Depth rules (a senior teacher reviews every card):
- core: 100-120 words, never under 95 (about six full sentences). The idea, WHY it holds, WHEN it applies, and the standard JEE case. No filler. The LAST sentence of every
  core states a limit, when the result fails, or the exam condition under which it is used.
- formula: a real equation or inequality in LaTeX (it contains = or ≤ ≥ < >, e.g. "f_s \\le \\mu_s N"), never a word formula or a bare
  expression; null when the idea has no equation.
- text fields (title, gist, core, example, shortcut, insight, trap) are plain Unicode: v₀, ½at², √(2gh), θ, μ, Δx, ≤, 10⁻³ -
  never "$", "\\" or LaTeX (only the formula field is LaTeX).
- figure: REQUIRED on every card - a Figure Kit spec object with a "family" from the families listed; never omitted or null.
- example: ends with one line that starts "Check:" giving a unit or sanity check of the answer.
- trap: must be true under NCERT's signed (vector) convention; never a magnitude trick like "(v+u) not (v-u)"; name the mistake.
- example: a worked problem with real numbers and SI units, every step shown, arithmetic exactly right, ending in the answer.
- trap: a genuine mistake students really make in exams (wrong sign, wrong body, wrong unit, wrong condition); always give one.
- title: plain text with Unicode symbols (fₛ ≤ μₛN, v = u + at), never LaTeX or $...$.
- figure: every free-body diagram includes the weight mg (unless the card has no gravity); arrow directions and signs match the example.
- recoil / explosion ideas: collision family, "before" = one body at rest (v "0"), "after" = the pieces moving apart (dir left / right).
- every body in a mechanics figure has its forces drawn; a zero quantity gets no arrow.
- insight: must add something NOT already in core (a deeper reason, a limiting case, a real-world picture).
- shortcut: a usable exam rule, not a restatement of the law.
- third-law ideas: the figure shows the force pair on two different bodies (mechanics family, two bodies, F₁₂ on one, F₂₁ on the other).
- forces in a figure are the real forces only; resolved components (mg sin θ ...) are optional and drawn dashed by the code.
Reply with minified JSON (no indentation, no line breaks inside the JSON)."""


class _At:
    """A heading found by name: behaves like the re.Match the splitter uses (group(1) = section number, group(2) = heading)."""

    def __init__(self, k, head, a, b):
        self._g, self._a, self._b, self.lastindex = (None, k, head), a, b, 2

    def group(self, i=0):
        return self._g[i]

    def start(self):
        return self._a

    def end(self):
        return self._b


TOC_FIX = True
SUBHEAD_FIX = True


def ncert_sections(run, chapter: str, _url: str | None = None, _num: int | None = None) -> dict[str, str]:
    """NCERT chapter text by section (4.1 ... 4.11), from the textbook PDF fetched once (cached blob). {} when refused.
    Root (17 Dec, p-block): a chapter whose ncert has "extra" PDFs (pre-2023 XI Unit 11 for groups 13-14) merges their sections."""
    import io

    from pypdf import PdfReader
    from pypdf._configuration import CURRENT_CONFIGURATION, get_configuration
    if get_configuration().stream_parsing_work_maximum_count < 400_000_000:  # NCERT Biology pages carry very long (figure-heavy) content streams
        import dataclasses
        CURRENT_CONFIGURATION.set(dataclasses.replace(get_configuration(), stream_parsing_work_maximum_count=400_000_000, zlib_maximum_output_length=300_000_000,
                                                      zlib_maximum_recovery_input_length=60_000_000, maximum_declared_stream_length=300_000_000,
                                                      stream_decoding_work_maximum_length=2_000_000_000))
    from ..importer import chapter_index
    meta = (chapter_index().get(chapter) or {}).get("ncert") or {}
    if meta.get("lab") and not _url:  # root (iteration 99): lab-manual source mode - the JEE-listed experiments of the NCERT Lab Manual
        from .labman import lab_sections
        return lab_sections(chapter, meta["lab"])
    url = _url or NCERT_PDF.get(chapter) or meta.get("url")  # Phase 62: any chapter's NCERT PDF from the chapter index
    num = _num or (4 if chapter in NCERT_PDF else int(meta.get("chapter") or 0))
    if not _url and meta.get("extra"):
        merged = {}
        for x in meta["extra"]:
            merged.update(ncert_sections(run, chapter, x["url"], int(x["chapter"])))
        merged.update(ncert_sections(run, chapter, url, num))
        return merged
    raw = run.fetch(url, binary=True) if url else None
    if not raw:
        return {}
    from .pdftext import text as _pdf_text
    t = _pdf_text(raw)  # memory-safe child process, cached once per PDF (identical pypdf text whenever pypdf fits in 2.5 GB)
    full = t
    t = t[: t.find("SUMMARY")] if "SUMMARY" in t else t
    if len(re.findall(rf"\n{num}\.\d{{1,2}}\s+[A-Z][A-Z’'\-, ]{{5,}}\n", "\n" + t)) < 3 and "SUMMARY" in full:
        t = full[: full.rfind("SUMMARY")]  # batch 3: a "SUMMARY" in an early box cut the chapter after two sections
    name = re.escape((chapter_index().get(chapter) or {}).get("name", "LAWS OF MOTION").upper())
    t = re.sub(rf"\n\s*(Rationalised \d{{4}}-\d{{2}}|PHYSICS|LAWS OF MOTION|{name}S?)\s*\n", "\n", t)
    t = "\n" + t
    # Class XII PDFs fake bold by repeating text: "1.11.11.11.1 Types ofTypes ofTypes of" -> "1.1 Types of" (3+ repeats collapse)
    t_raw = t
    t = re.sub(r"(\d+\.\d+)(?:\1){2,}", r"\1", t)
    t = re.sub(r"([^\n]{3,40}?)(?:\1){2,}", r"\1", t)
    heads = list(re.finditer(rf"\n({num}\.\d{{1,2}})\s*([A-Z][A-Z’'\-, ?]{{3,}})\n", t))  # "11.7THERMODYNAMIC": no space; "8.1 WHAT IS A CELL?"
    canon0 = [x for x in (chapter_index().get(chapter) or {}).get("subtopics") or [] if x.get("section") and re.fullmatch(r"[\d.]+", str(x["section"]))]  # iteration 104: no synthetic s9x
    if len(heads) < 3 or ("chem" in chapter and len({m.group(1) for m in heads}) < len(canon0)):  # Chemistry PDFs: mixed-case headings
        old_heads = heads
        canon = sorted({str(x.get("section")) for x in canon0}
                       | {f"{num}.1"}, key=lambda k: [int(v) for v in k.split(".")])
        heads, pos = [], 0  # walk the chapter's own section numbers in order: the first "\n6.3 Letter" after the previous one
        names = {str(x["section"]): x["name"] for x in canon0}
        words = lambda z: {w[:6] for w in re.findall(r"[a-z]{4,}", z.lower())}
        sq = lambda z: re.sub(r"[^a-z]", "", z.lower())  # "Mphase" (index) vs "M Phase" (book)
        same = lambda a, b: bool(words(a) & words(b)) or (len(sq(b)) >= 5 and sq(b)[:8] in sq(a)) or (len(sq(a)) >= 5 and sq(a)[:8] in sq(b))
        for k in canon:  # the heading must share a word with the chapter index's name for that section (no "6.8" from a table)
            m = next((h for h in re.compile(rf"\n({re.escape(k)})\s*([A-Za-z][^\n]{{2,60}})\n").finditer(t, pos)
                      if k not in names or k.endswith(".1") or same(h.group(2), names[k])), None)
            if m:
                heads.append(m)
                pos = m.end()
        if len(heads) < len(old_heads):
            heads = old_heads
    # a bold heading the PDF repeats glyph by glyph ("3.11  3.11  3.11  CCCCCELLS...") is kept with an empty heading
    # (the rollout names it from its subtopic); its number is never lost
    known = {m.group(1) for m in heads}
    for m in re.finditer(rf"\n({num}\.\d{{1,2}})(?:\s+\1){{2,}}[^\n]*\n", t):
        if m.group(1) not in known:
            heads.append(m)
            known.add(m.group(1))
    heads.sort(key=lambda m: m.start())
    # 18 Dec (Biology): a section of the chapter index still missing is looked for between its neighbours, by its own name
    # ("10.3 Significance of Mitosis" in mixed case between the bold 10.2 and 10.4)
    idx_names = {str(x["section"]): x["name"] for x in canon0 if re.fullmatch(r"[\d.]+", str(x["section"]))}  # iteration 103: synthetic s91-s93 ("NEET PYQ") have no printed heading
    _w = lambda z: {w[:6] for w in re.findall(r"[a-z]{4,}", z.lower())}
    for k, nm in sorted(idx_names.items(), key=lambda kv: [int(v) if v.isdigit() else 999 for v in kv[0].split(".")]):  # iteration 103: "NEET PYQ" (s93) sorts last
        if k in known or not k.startswith(f"{num}."):
            continue
        prev = max((m.start() for m in heads if [int(v) for v in m.group(1).split(".")] < [int(v) for v in k.split(".")]), default=0)
        nxt = min((m.start() for m in heads if [int(v) for v in m.group(1).split(".")] > [int(v) for v in k.split(".")]), default=len(t))
        m = next((h for h in re.compile(rf"\n({re.escape(k)})\s+([A-Za-z][^\n]{{2,60}})\n").finditer(t, prev + 1, nxt) if _w(h.group(2)) & _w(nm)), None)
        if m:
            heads.append(m)
            known.add(k)
    heads.sort(key=lambda m: m.start())
    # iteration 98: a chapter-index section still missing - "3.5.  Transpose" (trailing dot), small caps read as lower case, or no
    # printed heading at all: its first subsection "10.5.1 ..." starts it. Always between its neighbours, never from a table / figure.
    for k, nm in sorted(idx_names.items(), key=lambda kv: [int(v) for v in kv[0].split(".")]) if SUBHEAD_FIX else []:
        if k in known or not k.startswith(f"{num}."):
            continue
        kk = [int(v) for v in k.split(".")]
        prev = max((m.end() for m in heads if [int(v) for v in m.group(1).split(".")] < kk), default=0)
        nxt = min((m.start() for m in heads if [int(v) for v in m.group(1).split(".")] > kk), default=len(t))
        m = next((h for h in re.compile(rf"\n({re.escape(k)})\.?\s+([A-Za-z][^\n]{{2,60}})\n").finditer(t, prev, nxt) if _w(h.group(2)) & _w(nm)), None) \
            or re.compile(rf"\n({re.escape(k)})\.1\.?\s+([A-Z][^\n]{{2,60}})\n").search(t, prev, nxt)
        if not m:  # the heading line is the section's own name (number drawn, not typed / small caps): case-insensitive, in order
            nm_re = r"\s+".join(re.escape(w) for w in re.sub(r"[’']", " ", nm).split())
            h = re.compile(rf"\n(?:{re.escape(k)}\.?\s+)?{nm_re}\s*\n", re.I).search(t, prev, nxt)
            m = _At(k, h.group(0).strip(), h.start(), h.end()) if h else None
        if m:
            heads.append(m)
            known.add(k)
    heads.sort(key=lambda m: m.start())
    # batch 3: a last section whose heading the PDF prints in mixed case ("13.8 The Simple Pendulum"), after the last bold one
    last = heads[-1].start() if heads else 0
    for m in re.finditer(rf"\n({num}\.\d{{1,2}})\s+([A-Z][a-z][A-Za-z’'\-, ]{{4,60}})\n", t):
        nxt = max((int(k.split(".")[1]) for k in known), default=0) + 1
        if m.group(1) not in known and m.start() > last and int(m.group(1).split(".")[1]) == nxt:
            heads.append(m)
            known.add(m.group(1))
            last = m.start()
    old_ed = meta.get("edition") == "pre-2023"  # root (17 Dec): the old p-block PDFs: "7.10 Group 16", "11.1 GROUP 13 ELEMENTS: THE BORON"
    hc = r"[A-Za-z0-9’'\-,:—() ]" if old_ed else r"[A-Za-z’'\-, ]"
    if len(heads) < 3 or old_ed:  # Chemistry: small-caps headings extract as mixed case ("Uncertainty in meaSUrement") -> scan in order
        heads, pos, k, skipped = [], 0, 1, False
        verbs = re.compile(r"(calculate|determine|what|how|which|why|explain|define|find|write|if|a |an |the following)", re.I)
        while True:
            m = next((m for m in re.finditer(rf"\n({num}\.{k})\s*([A-Za-z]{hc}{{3,60}})\n", t[pos:])
                      if not verbs.match(m.group(2))), None)
            if not m and not skipped:  # a number the book skips (rationalised Chemistry 1.8 -> 1.10)
                skipped, k = True, k + 1
                continue
            if not m:
                break
            m = re.compile(rf"\n({num}\.{k})\s*([A-Za-z]{hc}{{3,60}})\n").search(t, pos + m.start())
            heads.append(m)
            pos, k = m.end() - 1, k + 1
    if old_ed:  # old PDFs: a real heading is printed bold (number repeated: "7.57.57.5 Nitric AcidNitric Acid") or in capitals
        # ("11.5 GROUP 14 ELEMENTS"); questions and exercises are neither. Two-column pages extract out of order: page order kept.
        seen = {}
        pat = rf"\n({num}\.\d{{1,2}})(?:(?:\1){{2,}}\s*([^\n]{{2,240}})|\s+([A-Z][A-Z0-9 :,\-—]{{3,60}})\n)"
        for x in re.finditer(pat, t_raw):
            if x.group(1) not in seen:
                seen[x.group(1)] = x
        hs = sorted(seen.values(), key=lambda m: m.start())
        col = lambda z: re.sub(r"([^\n]{3,40}?)(?:\1){2,}", r"\1", re.sub(r"(\d+\.\d+)(?:\1){2,}", r"\1", z))  # noqa: E731
        out = {}
        for i, m in enumerate(hs):
            end = hs[i + 1].start() if i + 1 < len(hs) else len(t_raw)
            head = col(m.group(2) or m.group(3) or "").strip()
            head = re.sub(r"\s+", " ", re.split(r"(?<=[a-z])(?=[A-Z][a-z])", head)[0] if m.group(2) else head)[:60].title()
            out[m.group(1)] = head + "\n" + re.sub(r"[ \t]+", " ", col(t_raw[m.end():end])).strip()
        return out
    # root (iteration 98): the chapter-opening contents box ("13.1 Biodiversity\n13.2 Biodiversity Conservation", or bare "1.4\n")
    # was taken as the real headings, so a section's text landed in its neighbour. The book prints a real section heading in capitals
    # ("13.2 BIODIVERSITY CONSERVATION"): walking the sections in order, a head that is not in capitals takes the first capitals
    # heading of the same number after the previous section (no capitals heading for that number -> unchanged; Chemistry small caps).
    if TOC_FIX:
        pos = 0
        caps = lambda k: re.compile(rf"\n({re.escape(k)})\s+([A-Z][A-Z0-9’'\-–,:() ?]{{3,}})(?:\n|$)")  # noqa: E731
        for i, m in enumerate(heads):
            g2 = (m.group(2) if m.lastindex and m.lastindex >= 2 else "") or ""
            if not (g2.strip() and g2.upper() == g2):
                c = caps(m.group(1)).search(t, pos)
                if c:
                    heads[i] = m = c
            pos = m.end()
        heads.sort(key=lambda m: m.start())
    out = {}
    for i, m in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(t)
        head = re.sub(r"\s+", " ", m.group(2)).strip().title() if m.lastindex and m.lastindex >= 2 and not re.match(r"\d", m.group(2) or "") else ""
        body = re.sub(r"[ \t]+", " ", t[m.end():end]).strip()
        out[m.group(1)] = (head + "\n" + body) if head else "\n" + body  # an empty first line = heading to be named
    return out


SMALL = {"of", "the", "and", "a", "an", "in", "on", "to", "for", "by", "at", "with"}


def heading_case(h: str) -> str:
    """'NEWTON’S SECOND LAW OF MOTION' -> 'Newton’s Second Law of Motion' (str.title() gives 'Newton’S')."""
    ws = h.strip().lower().split()
    return " ".join(w if (i and w in SMALL) else w[:1].upper() + w[1:] for i, w in enumerate(ws))


def ncert_tags(secs: dict[str, str], book: str = "NCERT Physics XI") -> dict[str, str]:
    """Section number -> tag, taken from the parsed NCERT section list (never written by a model)."""
    return {k: f"{book}, {k} {heading_case(v.split(chr(10), 1)[0])}" for k, v in secs.items()}


def grounding(run, chapter: str) -> tuple[str, str]:
    """(source name, text). NCERT first; a TLS / robots refusal is recorded by run.fetch and OpenStax is used instead."""
    secs = ncert_sections(run, chapter)
    if secs:
        return "NCERT Physics XI Part I, Chapter 4 (ncert.nic.in)", "\n\n".join(f"[{k}] {v}" for k, v in secs.items() if k not in ("4.1",))
    slugs = sorted({s for v in OPENSTAX.values() for s in v})
    return "OpenStax University Physics Vol 1 (CC BY 4.0)", page_notes(run, slugs, limit=9000)


LATEX = ("frac|dfrac|mu|theta|sin|cos|tan|vec|alpha|beta|gamma|Delta|delta|omega|Omega|sqrt|times|cdot|pi|rho|sigma|lambda|left|right|"
         "approx|le|ge|leq|geq|neq|text|mathrm|hat|dot|ddot|propto|infty|sum|int|partial|nabla|circ|quad|phi|tau|eta|epsilon|varepsilon|"
         "kappa|nu|Rightarrow|rightarrow|to|prime|log|ln|exp|max|min|Sigma|Phi|Theta|Lambda|psi|chi|xi|zeta|pm|mp|div|equiv|sim|overline|"
         "underline|mathbf|boldsymbol|tfrac|cdots|ldots|perp|parallel|angle|triangle|uparrow|downarrow|leftarrow|longrightarrow")


def _json(text: str):
    m = re.search(r"\{.*\}|\[.*\]", text or "", re.S)
    if not m:
        return None
    # models often write LaTeX with single backslashes ("\frac", "\mu"): double them before parsing (an already-doubled one is kept)
    t = re.sub(r"(?<!\\)\\(" + LATEX + r")(?![a-zA-Z])", r"\\\\\1", m.group(0))
    try:
        return json.loads(t)
    except json.JSONDecodeError:
        return None


DRAFT_EXTRA: dict = {}  # Phase 62 (root): Gemini thinking_level for drafting, set by the rollout after the draft sensitivity check


CHECK_NO_THINK = False  # Phase 62 (root, d): the rollout's Haiku spot / full check runs without hidden thinking
CHAPTER_LINE = "Chapter: Laws of Motion, NCERT Class 11 Physics, Chapter 4 (sections 4.1 Introduction ... 4.11 Solving problems in mechanics)."
NUMBER = True
NUMBERED = (' Write exactly {n} cards, one per idea, each with "n": the idea\'s number (1..{n}); never merge or skip an idea.')


def draft(run, model: str, ideas: list[tuple[str, str]], source: str, notes: str, rules: str = "", exemplars: list | None = None,
          max_tokens: int | None = None, kit_doc: str | None = None) -> list[dict]:
    lst = "\n".join(f"{i + 1}. ({sec}) {idea}" for i, (sec, idea) in enumerate(ideas))
    ex = ""
    if exemplars:
        ex = ("\nThree model cards from a senior teacher, for the LEVEL of depth and exactness only. For ideas they cover, write your "
              "own different card: never paraphrase them.\n" + "\n".join(json.dumps({k: c.get(k) for k in ("title", "gist", "core", "formula",
              "example", "shortcut", "insight", "trap", "ncert")}, ensure_ascii=False) for c in exemplars) + "\n")
    prompt = f"""{CHAPTER_LINE}
Source text ({source}; use it for facts only, write everything in your own words):
{notes}

Write one Wit Card for each idea below, in this order:
{lst}

{CARD_DOC}
{rules}
{ex}
{kit_doc or KIT_DOC}

Reply as {{"cards": [ ... ]}}.{NUMBERED.format(n=len(ideas)) if DRAFT_EXTRA and NUMBER else ""}"""
    # Haiku 5.5 with max_tokens 16k ran out of tokens and returned no text (round 1): size it, or leave the default
    params = {"max_tokens": max_tokens} if max_tokens else ({"max_tokens": 16000} if model == "gemini" else None)
    if model == "gemini" and DRAFT_EXTRA:
        params = {**(params or {}), **DRAFT_EXTRA}
    r = _json(run.ai("text", *MODELS[model], SYSTEM, prompt, est=0.04, params=params))
    cards = [c for c in ((r or {}).get("cards", []) if isinstance(r, dict) else []) if isinstance(c, dict)]
    if DRAFT_EXTRA and NUMBER and not cards and len(ideas) > 1:  # Phase 62: an unparsable / cut reply -> two halves, once each
        h = (len(ideas) + 1) // 2
        return (draft(run, model, ideas[:h], source, notes, rules, exemplars, max_tokens, kit_doc)
                + draft(run, model, ideas[h:], source, notes, rules, exemplars, max_tokens, kit_doc))
    if DRAFT_EXTRA and NUMBER and len(ideas) > 1:  # Phase 62: ideas the drafter skipped are asked for once more, together (not dropped)
        have = {c.get("n") for c in cards}
        miss = [k for k in range(len(ideas)) if k + 1 not in have] if all(isinstance(c.get("n"), int) for c in cards) else []
        if miss and len(miss) < len(ideas):
            more = draft(run, model, [ideas[k] for k in miss], source, notes, rules, exemplars, max_tokens, kit_doc)
            for k, c in zip(miss, more):
                c["n"] = k + 1
            cards = sorted(cards + more, key=lambda c: c.get("n") or 0)
    return cards


def copied_run(card: dict, source: str, n: int = 12) -> str | None:
    """The first run of n+ words the card shares with the source text, else None."""
    norm = lambda t: re.findall(r"[a-z0-9]+", t.lower())
    src = norm(source)
    grams = {" ".join(src[i:i + n]) for i in range(len(src) - n + 1)}
    for f in ("title", "gist", "core", "example", "shortcut", "insight", "trap"):
        w = norm(card.get(f) or "")
        for i in range(len(w) - n + 1):
            if " ".join(w[i:i + n]) in grams:
                return " ".join(w[i:i + n])
    return None


def problems(card: dict) -> list[str]:
    """Schema v3 checks the script can make (the checker model reviews facts, numbers and the figure's physics)."""
    p = []
    for f in ("title", "gist", "core", "shortcut", "insight", "ncert", "figure"):
        if not card.get(f):
            p.append(f"missing {f}")
    words = len((card.get("core") or "").split())
    if not 60 <= words <= 125:
        p.append(f"core {words} words")
    if len(card.get("gist") or "") > 160:
        p.append(f"gist {len(card['gist'])} chars")
    if len(card.get("example") or "") > 560:
        p.append(f"example {len(card['example'])} chars")
    if len(card.get("title") or "") > 60:
        p.append("title > 60 chars")
    if card.get("figure"):
        p += [f"figure: {e}" for e in kit.validate(card["figure"])]
    return p


CHECK_SYS = ("You are a senior JEE physics examiner checking revision cards written by another model. Check every fact, number, unit, "
             "sign, worked-example arithmetic, whether the trap is a real common error, whether the insight adds something, and whether "
             "the figure spec shows the card's own idea with physically right forces. Reply with minified JSON only.")


CHECK_SYS_TEXT = CHECK_SYS.split(", and whether the figure")[0] + ". Reply with minified JSON only."


def check(run, model: str, cards: list[dict], source_names: str, text_only: bool = False) -> list[dict]:
    """The other family checks: only flags, each with a targeted rewrite of that one field (a figure rewrite is a full spec).
    text_only (cost lever, Phase 61 fix): the figure is left to the script rules + the per-card vision judge, so the checker reads
    no spec and no Figure Kit rules (about a third fewer input tokens)."""
    keys = ("title", "gist", "core", "formula", "example", "shortcut", "insight", "trap") + (() if text_only else ("ncert", "figure"))
    body = json.dumps([{k: c.get(k) for k in keys} for c in cards], ensure_ascii=False, separators=(",", ":"))
    rules = "" if text_only else f"Figure spec rules: {KIT_DOC[:1200]}\n\n"
    prompt = (f"Source: {source_names}. Cards (numbered from 0):\n{body}\n\n{rules}"
              'Return {"flags":[{"card":0,"field":"trap","issue":"<what is wrong, max 20 words>","rewrite":<the corrected field value>}]} with ONLY '
              "real errors or clear weaknesses (an empty list is fine), at most 6 flags, no prose outside the JSON. Keep rewrites within "
              "the field's length rules (a figure rewrite is a complete figure spec).")
    # Claude through the proxy returns EMPTY text when it reaches max_tokens, so a 1,500 cap loses every flag (gold run 1:
    # 16 / 16 empty replies). The cap is 4,000 with a terse reply asked for; the real output is what the ledger shows.
    t = run.ai("text", *MODELS[model], CHECK_SYS_TEXT if text_only else CHECK_SYS, prompt, est=0.03, params={"max_tokens": 4000, **({"extra_body": {"thinking": {"type": "disabled"}}} if CHECK_NO_THINK and model == "haiku" else {})})
    r = _json(t)
    if isinstance(r, dict):
        return r.get("flags", [])
    out = []  # a reply cut at max_tokens: keep every complete flag object
    for m in re.finditer(r'\{"card":\s*\d+.*?"rewrite":\s*(?:"(?:[^"\\]|\\.)*"|\{.*?\}|null)\s*\}', t or "", re.S):
        f = _json(m.group(0))
        if isinstance(f, dict):
            out.append(f)
    return out


META_RW = re.compile(r"\bno changes? (?:is |are )?(?:needed|required|necessary|made)\b|^\(?\s*no changes?\s*\)?\s*[.:]?\s*$|^\(?\s*unchanged\b|\bN/A\b|\bkeep(?:s)? (?:it |this )?as is\b|\bnothing to (?:change|fix)\b|^\(.*\)$", re.I)


def bad_rewrite(old, new) -> bool:
    """Phase 62 iteration-90 gate: an editor rewrite that is meta-text ('(no change needed)', 'unchanged', 'N/A') or shorter
    than 60 % of the original never replaces it - the original is kept."""
    if not isinstance(new, str) or not new.strip():
        return True
    if META_RW.search(new.strip()):
        return True
    return isinstance(old, str) and len(old.strip()) >= 20 and len(new.strip()) < 0.6 * len(old.strip())


def apply_flags(cards: list[dict], flags: list[dict]) -> int:
    n = 0
    for f in flags:
        i, field = f.get("card"), f.get("field")
        rw = f.get("rewrite")
        ok = isinstance(rw, str) and rw.strip() and field != "ncert" and (field != "core" or 85 <= len(rw.split()) <= 125)
        if isinstance(i, int) and 0 <= i < len(cards) and field in cards[i] and ok and not bad_rewrite(cards[i][field], rw):  # an empty / short / null rewrite never lands
            cards[i].setdefault("_was", {})[field] = cards[i][field]
            cards[i][field] = f["rewrite"]
            n += 1
    return n


# the Phase 61 draft prompt, kept for the Phase 62 gate trial (old vs new on the same briefs)
DEPTH_P61 = DEPTH.replace('- core: 100-120 words, never under 95 (about six full sentences). The idea,', '- core: 90-120 words. The idea,').replace('- formula: a real equation or inequality in LaTeX (it contains = or ≤ ≥ < >, e.g. "f_s \\le \\mu_s N"), never a word formula or a bare\n  expression; null when the idea has no equation.\n- figure: REQUIRED on every card - a Figure Kit spec object with a "family" from the families listed; never omitted or null.', '- formula: a real equation in LaTeX (symbols and =, e.g. "f_s \\le \\mu_s N"), never a word formula; null when the idea has none.')
