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
- {"family":"oxnum","formula":"Cr₂O₇²⁻","charge":-2} : oxidation number of every element by the NCERT rules, arithmetic shown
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


def ncert_sections(run, chapter: str) -> dict[str, str]:
    """NCERT chapter text by section (4.1 ... 4.11), from the textbook PDF fetched once (cached blob). {} when refused."""
    import io

    from pypdf import PdfReader
    from ..importer import chapter_index
    meta = (chapter_index().get(chapter) or {}).get("ncert") or {}
    url = NCERT_PDF.get(chapter) or meta.get("url")  # Phase 62: any chapter's NCERT PDF from the chapter index
    num = 4 if chapter in NCERT_PDF else int(meta.get("chapter") or 0)
    raw = run.fetch(url, binary=True) if url else None
    if not raw:
        return {}
    t = "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(raw)).pages)
    full = t
    t = t[: t.find("SUMMARY")] if "SUMMARY" in t else t
    if len(re.findall(rf"\n{num}\.\d{{1,2}}\s+[A-Z][A-Z’'\-, ]{{5,}}\n", "\n" + t)) < 3 and "SUMMARY" in full:
        t = full[: full.rfind("SUMMARY")]  # batch 3: a "SUMMARY" in an early box cut the chapter after two sections
    name = re.escape((chapter_index().get(chapter) or {}).get("name", "LAWS OF MOTION").upper())
    t = re.sub(rf"\n\s*(Rationalised \d{{4}}-\d{{2}}|PHYSICS|LAWS OF MOTION|{name}S?)\s*\n", "\n", t)
    t = "\n" + t
    heads = list(re.finditer(rf"\n({num}\.\d{{1,2}})\s*([A-Z][A-Z’'\-, ]{{3,}})\n", t))  # "11.7THERMODYNAMIC": no space
    canon0 = [x for x in (chapter_index().get(chapter) or {}).get("subtopics") or [] if x.get("section")]
    if len(heads) < 3 or ("chem" in chapter and len({m.group(1) for m in heads}) < len(canon0)):  # Chemistry PDFs: mixed-case headings
        old_heads = heads
        canon = sorted({str(x.get("section")) for x in (chapter_index().get(chapter) or {}).get("subtopics") or [] if x.get("section")}
                       | {f"{num}.1"}, key=lambda k: [int(v) for v in k.split(".")])
        heads, pos = [], 0  # walk the chapter's own section numbers in order: the first "\n6.3 Letter" after the previous one
        names = {str(x["section"]): x["name"] for x in canon0}
        words = lambda z: {w[:6] for w in re.findall(r"[a-z]{4,}", z.lower())}
        for k in canon:  # the heading must share a word with the chapter index's name for that section (no "6.8" from a table)
            m = next((h for h in re.compile(rf"\n({re.escape(k)})\s*([A-Za-z][^\n]{{2,60}})\n").finditer(t, pos)
                      if k not in names or k.endswith(".1") or words(h.group(2)) & words(names[k])), None)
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
    # batch 3: a last section whose heading the PDF prints in mixed case ("13.8 The Simple Pendulum"), after the last bold one
    last = heads[-1].start() if heads else 0
    for m in re.finditer(rf"\n({num}\.\d{{1,2}})\s+([A-Z][a-z][A-Za-z’'\-, ]{{4,60}})\n", t):
        nxt = max((int(k.split(".")[1]) for k in known), default=0) + 1
        if m.group(1) not in known and m.start() > last and int(m.group(1).split(".")[1]) == nxt:
            heads.append(m)
            known.add(m.group(1))
            last = m.start()
    if len(heads) < 3:  # Chemistry: small-caps headings extract as mixed case ("Uncertainty in meaSUrement") -> scan in order
        heads, pos, k, skipped = [], 0, 1, False
        verbs = re.compile(r"(calculate|determine|what|how|which|why|explain|define|find|write|if|a |an |the following)", re.I)
        while True:
            m = next((m for m in re.finditer(rf"\n({num}\.{k})\s*([A-Za-z][A-Za-z’'\-, ]{{3,60}})\n", t[pos:])
                      if not verbs.match(m.group(2))), None)
            if not m and not skipped:  # a number the book skips (rationalised Chemistry 1.8 -> 1.10)
                skipped, k = True, k + 1
                continue
            if not m:
                break
            m = re.compile(rf"\n({num}\.{k})\s*([A-Za-z][A-Za-z’'\-, ]{{3,60}})\n").search(t, pos + m.start())
            heads.append(m)
            pos, k = m.end() - 1, k + 1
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
