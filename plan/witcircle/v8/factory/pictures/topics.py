"""Biology pictures: what to look for, chapter by chapter (all 32). LABEL = searches for labelled diagrams (each label
becomes a "Which part is marked B?" card); GROUPS = NCERT's own examples and types, each with a photo search, for
"Which of these is shown?" cards (the distractors come from the same group). A name is used only if NCERT's chapter
prints it (ncert_index), so nothing outside the syllabus gets in."""

LABEL = {
    "The Living World": ["taxonomic hierarchy", "herbarium specimen sheet"],
    "Biological Classification": ["bacteriophage structure", "prokaryote cell structure", "virus structure diagram", "tobacco mosaic virus structure", "lichen structure", "Euglena diagram", "Paramecium diagram", "Amoeba diagram"],
    "Plant Kingdom": ["moss life cycle", "fern life cycle", "Funaria moss diagram", "Marchantia diagram", "Chlamydomonas diagram", "pine life cycle", "alternation of generations plant", "Spirogyra diagram"],
    "Morphology of Flowering Plants": ["flower parts diagram", "mature flower diagram", "root zones diagram", "leaf parts diagram", "seed structure diagram", "monocot seed diagram", "placentation types", "inflorescence types diagram", "fruit structure diagram", "leaf morphology"],
    "Anatomy of Flowering Plants": ["dicot stem cross section", "monocot stem cross section", "dicot root cross section", "monocot root cross section", "leaf cross section diagram", "stomata diagram", "vascular bundle diagram", "xylem phloem diagram", "plant tissue diagram"],
    "Cell: The Unit of Life": ["animal cell structure", "plant cell structure", "prokaryote cell", "bacterial cell structure", "mitochondrion structure", "chloroplast structure", "Golgi apparatus diagram", "endoplasmic reticulum diagram", "cell nucleus diagram", "cilium structure", "centriole structure", "cell membrane diagram", "chromosome structure diagram"],
    "Biomolecules": ["amino acid structure", "nucleotide structure", "peptide bond", "enzyme substrate diagram", "phospholipid structure", "triglyceride structure", "glucose structure"],
    "Cell Cycle and Cell Division": ["mitosis diagram", "meiosis diagram", "cell cycle diagram", "crossing over chiasma", "spindle apparatus", "synaptonemal complex"],
    "Photosynthesis in Higher Plants": ["chloroplast structure", "Z scheme photosynthesis", "Calvin cycle diagram", "C4 photosynthesis diagram", "ATP synthase diagram", "light reactions thylakoid", "Kranz anatomy"],
    "Respiration in Plants": ["glycolysis diagram", "citric acid cycle", "electron transport chain", "ATP synthase diagram", "mitochondrion structure", "cellular respiration diagram"],
    "Plant Growth and Development": ["seed germination diagram", "plant meristem diagram", "plant growth curve"],
    "Sexual Reproduction in Flowering Plants": ["flower structure diagram", "anther cross section", "pollen grain structure", "ovule structure", "embryo sac diagram", "double fertilization diagram", "dicot embryo diagram", "seed germination structure", "pistil diagram"],
    "Principles of Inheritance and Variation": ["Punnett square", "pedigree chart", "Drosophila diagram", "sickle cell", "sex determination diagram", "chromosome diagram", "monohybrid cross"],
    "Molecular Basis of Inheritance": ["DNA double helix", "DNA replication fork", "nucleosome structure", "transcription diagram", "tRNA structure", "lac operon", "translation ribosome diagram", "nucleotide structure", "RNA polymerase transcription"],
    "Microbes in Human Welfare": ["biogas plant diagram", "sewage treatment diagram", "activated sludge diagram", "root nodule diagram", "fermenter diagram"],
    "Organisms and Populations": ["logistic growth curve", "age pyramid", "population growth curve", "predator prey", "biome diagram"],
    "Ecosystem": ["food chain diagram", "food web diagram", "ecological pyramid", "pond ecosystem diagram", "carbon cycle diagram", "phosphorus cycle diagram", "energy flow ecosystem", "ecological succession"],
    "Biodiversity and Conservation": ["species area relationship", "biodiversity diagram"],
    "Animal Kingdom": ["sponge structure diagram", "Hydra anatomy", "earthworm anatomy", "cockroach anatomy", "frog anatomy", "body symmetry animals", "coelom diagram", "chordate features diagram", "Obelia diagram", "Planaria anatomy", "Ascaris diagram"],
    "Structural Organisation in Animals": ["frog anatomy", "frog internal organs", "epithelium types diagram", "neuron structure", "skeletal muscle diagram", "connective tissue diagram", "cartilage diagram", "bone tissue diagram", "cockroach anatomy", "earthworm anatomy"],
    "Breathing and Exchange of Gases": ["respiratory system diagram", "alveolus diagram", "lungs diagram", "lung volumes spirometry", "oxygen hemoglobin dissociation curve", "human respiratory system", "breathing mechanism diaphragm"],
    "Body Fluids and Circulation": ["heart diagram", "heart conduction system", "electrocardiogram", "cardiac cycle diagram", "blood cells diagram", "double circulation", "lymphatic system diagram", "human heart anatomy"],
    "Excretory Products and their Elimination": ["nephron diagram", "kidney structure", "urinary system diagram", "glomerulus diagram", "juxtaglomerular apparatus", "countercurrent multiplier", "kidney cross section"],
    "Locomotion and Movement": ["sarcomere diagram", "skeletal muscle structure", "human skeleton", "vertebral column", "synovial joint", "skull diagram", "pelvic girdle", "pectoral girdle", "actin myosin diagram", "rib cage diagram", "muscle fibre structure"],
    "Neural Control and Coordination": ["neuron structure", "synapse diagram", "human brain diagram", "eye anatomy", "ear anatomy", "reflex arc", "action potential", "myelinated neuron", "cochlea diagram", "retina diagram"],
    "Chemical Coordination and Integration": ["endocrine system diagram", "pituitary gland diagram", "thyroid gland diagram", "adrenal gland diagram", "pancreatic islet diagram", "endocrine glands human"],
    "Human Reproduction": ["male reproductive system", "female reproductive system", "sperm structure", "ovum structure", "seminiferous tubule", "testis diagram", "ovary follicle diagram", "menstrual cycle diagram", "placenta diagram", "blastocyst diagram", "spermatogenesis diagram", "oogenesis diagram", "mammary gland diagram"],
    "Reproductive Health": ["intrauterine device diagram", "vasectomy diagram", "tubal ligation diagram", "contraception diagram"],
    "Evolution": ["homologous organs", "Darwin finches diagram", "Miller Urey experiment", "human evolution diagram", "geological time scale", "adaptive radiation", "forelimb homology"],
    "Human Health and Disease": ["Plasmodium life cycle", "antibody structure", "HIV structure", "lymphatic system organs", "lymph node diagram", "immunoglobulin structure"],
    "Biotechnology: Principles and Processes": ["restriction enzyme diagram", "plasmid diagram", "pBR322", "gel electrophoresis diagram", "polymerase chain reaction", "bioreactor diagram", "recombinant DNA diagram", "Ti plasmid", "cloning vector"],
    "Biotechnology and its Applications": ["Bt toxin diagram", "insulin structure", "RNA interference diagram", "gene therapy diagram", "proinsulin diagram", "transgenic diagram"],
}

# {chapter: {group: [(answer as NCERT prints it, photo search)]}}; a plain string is its own search.
GROUPS = {
    "The Living World": {"Taxonomical aids": [("Herbarium", "herbarium sheet specimen")],  # places (garden, museum, zoo) cannot be told from a photo
                         "Organisms named in NCERT": [("Mangifera indica", "Mangifera indica fruit"), ("Solanum tuberosum", "Solanum tuberosum potato plant"), ("Panthera leo", "Panthera leo"), ("Musca domestica", "Musca domestica"), ("Panthera tigris", "Panthera tigris"), ("Solanum nigrum", "Solanum nigrum")]},
    "Biological Classification": {"Protists": ["Euglena", ("Paramoecium", "Paramecium caudatum"), ("Amoeba", "Amoeba proteus"), ("Trypanosoma", "Trypanosoma blood smear"), ("Plasmodium", "Plasmodium falciparum blood smear"), ("Diatoms", "diatoms microscope"), ("Dinoflagellates", "dinoflagellate microscope"), ("Slime moulds", "slime mold")],
                                  "Fungi": [("Penicillium", "Penicillium mold"), ("Aspergillus", "Aspergillus"), ("Rhizopus", "Rhizopus bread mold"), ("Mucor", "Mucor fungus"), ("Agaricus", "Agaricus mushroom"), ("Puccinia", "Puccinia rust"), ("Ustilago", "Ustilago smut"), ("Saccharomyces", "Saccharomyces cerevisiae"), ("Morchella", "Morchella morel"), ("Albugo", "Albugo candida"), ("Claviceps", "Claviceps purpurea ergot"), ("Neurospora", "Neurospora crassa")],
                                  "Bacteria and cyanobacteria": [("Nostoc", "Nostoc colony"), ("Anabaena", "Anabaena cyanobacteria"), ("Bacillus", "Bacillus bacteria rod"), ("Coccus", "cocci bacteria"), ("Vibrio", "Vibrio cholerae"), ("Spirillum", "spirillum bacteria")]},
    "Plant Kingdom": {"Algae": ["Chlamydomonas", "Volvox", "Ulothrix", "Spirogyra", "Chara", "Laminaria", "Fucus", "Dictyota", "Sargassum", "Polysiphonia", "Porphyra", "Gracilaria", "Gelidium", "Ectocarpus"],
                      "Bryophytes": [("Riccia", "Riccia liverwort"), ("Marchantia", "Marchantia polymorpha"), ("Funaria", "Funaria hygrometrica"), ("Polytrichum", "Polytrichum moss"), ("Sphagnum", "Sphagnum moss")],
                      "Pteridophytes": [("Selaginella", "Selaginella"), ("Equisetum", "Equisetum"), ("Dryopteris", "Dryopteris fern"), ("Pteris", "Pteris fern"), ("Adiantum", "Adiantum maidenhair fern"), ("Salvinia", "Salvinia"), ("Lycopodium", "Lycopodium"), ("Psilotum", "Psilotum nudum")],
                      "Gymnosperms": [("Cycas", "Cycas revoluta"), ("Pinus", "Pinus cone"), ("Cedrus", "Cedrus deodara"), ("Ginkgo", "Ginkgo biloba leaves"), ("Sequoia", "Sequoia tree")]},
    "Morphology of Flowering Plants": {"Root modifications": [("Prop roots", "banyan prop roots"), ("Stilt roots", "maize stilt roots"), ("Pneumatophores", "Rhizophora pneumatophores"), ("Tap root", "taproot carrot plant"), ("Fibrous roots", "fibrous root system grass")],
                                       "Stem modifications": [("Tendrils", "cucumber tendril"), ("Thorns", "Bougainvillea thorns"), ("Rhizome", "ginger rhizome"), ("Tuber", "potato tuber"), ("Corm", "Colocasia corm"), ("Offset", "Eichhornia crassipes"), ("Runner", "grass stolon runner"), ("Phylloclade", "Opuntia cladodes")],
                                       "Leaves": [("Reticulate venation", "reticulate venation leaf"), ("Parallel venation", "parallel venation leaf"), ("Pinnately compound leaf", "neem compound leaf"), ("Palmately compound leaf", "silk cotton palmate compound leaf"), ("Leaf tendril", "pea plant tendrils"), ("Leaf spines", "cactus spines")]},
    "Anatomy of Flowering Plants": {"Sections": [("Dicot stem", "dicot stem transverse section"), ("Monocot stem", "monocot stem transverse section"), ("Dicot root", "dicot root transverse section"), ("Monocot root", "monocot root transverse section"), ("Dorsiventral leaf", "dicot leaf cross section micrograph"), ("Isobilateral leaf", "monocot leaf cross section")]},
    "Cell: The Unit of Life": {"Cells and organelles": [("Mitochondria", "mitochondrion electron micrograph"), ("Chloroplast", "chloroplast electron micrograph"), ("Golgi apparatus", "Golgi apparatus electron micrograph"), ("Nucleus", "cell nucleus electron micrograph"), ("Red blood cells", "red blood cells micrograph"), ("Plant cells", "onion epidermis cells microscope"), ("Bacteria", "bacteria electron micrograph")]},
    "Cell Cycle and Cell Division": {"Stages of mitosis": [("Prophase", "prophase mitosis micrograph"), ("Metaphase", "metaphase mitosis micrograph"), ("Anaphase", "anaphase mitosis micrograph"), ("Telophase", "telophase mitosis micrograph"), ("Cytokinesis", "cytokinesis cleavage furrow")]},
    "Sexual Reproduction in Flowering Plants": {"Examples": [("Vallisneria", "Vallisneria"), ("Zostera", "Zostera marina"), ("Amorphophallus", "Amorphophallus titanum"), ("Yucca", "Yucca flower"), ("Commelina", "Commelina flower"), ("Viola", "Viola flower"), ("Oxalis", "Oxalis flower"), ("Water hyacinth", "Eichhornia crassipes flower")]},
    "Principles of Inheritance and Variation": {"Organisms used": [("Pisum sativum", "Pisum sativum pea plant"), ("Drosophila melanogaster", "Drosophila melanogaster"), ("Snapdragon", "Antirrhinum majus snapdragon")]},
    "Microbes in Human Welfare": {"Microbes": [("Lactobacillus", "Lactobacillus"), ("Saccharomyces cerevisiae", "Saccharomyces cerevisiae yeast"), ("Penicillium notatum", "Penicillium"), ("Aspergillus niger", "Aspergillus niger"), ("Trichoderma", "Trichoderma"), ("Streptococcus", "Streptococcus"), ("Clostridium", "Clostridium"), ("Rhizobium", "Rhizobium root nodules"), ("Nostoc", "Nostoc"), ("Methanobacterium", "Methanobacterium"), ("Propionibacterium", "Propionibacterium")]},
    "Organisms and Populations": {"Organisms": [("Cuscuta", "Cuscuta dodder"), ("Opuntia", "Opuntia cactus"), ("Calotropis", "Calotropis"), ("Ophrys", "Ophrys orchid"), ("Monarch butterfly", "monarch butterfly"), ("Cattle egret", "cattle egret"), ("Clown fish", "clownfish sea anemone"), ("Barnacles", "barnacles"), ("Kangaroo rat", "kangaroo rat"), ("Lichen", "lichen rock")]},
    "Ecosystem": {"Ecosystems": [("Pond", "pond ecosystem"), ("Forest", "tropical rainforest"), ("Grassland", "grassland savanna"), ("Desert", "desert landscape"), ("Wetland", "wetland marsh")]},
    "Biodiversity and Conservation": {"Extinct animals": [("Dodo", "dodo bird"), ("Quagga", "quagga"), ("Thylacine", "thylacine"), ("Steller's sea cow", "Steller's sea cow")],
                                      "Invasive species": [("Parthenium", "Parthenium hysterophorus"), ("Lantana", "Lantana camara"), ("Eicchornia", "Eichhornia crassipes"), ("Clarias gariepinus", "Clarias gariepinus")]},
    "Animal Kingdom": {"Porifera and Cnidaria": [("Sycon", "Sycon sponge"), ("Spongilla", "Spongilla"), ("Euspongia", "bath sponge Spongia"), ("Physalia", "Physalia physalis"), ("Adamsia", "sea anemone Adamsia"), ("Pennatula", "Pennatula sea pen"), ("Gorgonia", "Gorgonia sea fan"), ("Meandrina", "Meandrina brain coral"), ("Aurelia", "Aurelia aurita"), ("Obelia", "Obelia"), ("Hydra", "Hydra polyp")],
                       "Worms": [("Pleurobrachia", "Pleurobrachia"), ("Taenia", "Taenia solium"), ("Fasciola", "Fasciola hepatica"), ("Planaria", "Planaria flatworm"), ("Ascaris", "Ascaris lumbricoides"), ("Wuchereria", "Wuchereria bancrofti"), ("Ancylostoma", "Ancylostoma hookworm"), ("Nereis", "Nereis worm"), ("Pheretima", "earthworm Pheretima"), ("Hirudinaria", "Hirudinaria leech")],
                       "Arthropods and molluscs": [("Apis", "Apis honey bee"), ("Bombyx", "Bombyx mori"), ("Laccifer", "Laccifer lacca"), ("Anopheles", "Anopheles mosquito"), ("Locusta", "Locusta migratoria"), ("Limulus", "Limulus horseshoe crab"), ("Pila", "Pila apple snail"), ("Pinctada", "Pinctada pearl oyster"), ("Sepia", "Sepia cuttlefish"), ("Loligo", "Loligo squid"), ("Octopus", "Octopus"), ("Aplysia", "Aplysia sea hare"), ("Dentalium", "Dentalium tusk shell"), ("Chaetopleura", "Chaetopleura chiton")],
                       "Echinoderms and hemichordates": [("Asterias", "Asterias starfish"), ("Echinus", "Echinus sea urchin"), ("Antedon", "Antedon feather star"), ("Cucumaria", "Cucumaria sea cucumber"), ("Ophiura", "Ophiura brittle star"), ("Balanoglossus", "Balanoglossus acorn worm")],
                       "Fishes and amphibians": [("Petromyzon", "Petromyzon lamprey"), ("Myxine", "Myxine hagfish"), ("Scoliodon", "Scoliodon dogfish"), ("Pristis", "Pristis sawfish"), ("Trygon", "stingray Trygon"), ("Exocoetus", "Exocoetus flying fish"), ("Hippocampus", "Hippocampus seahorse"), ("Labeo", "Labeo rohita"), ("Catla", "Catla catla"), ("Betta", "Betta splendens"), ("Pterophyllum", "Pterophyllum angelfish"), ("Bufo", "Bufo toad"), ("Rana", "Rana frog"), ("Hyla", "Hyla tree frog"), ("Salamandra", "Salamandra salamander"), ("Ichthyophis", "Ichthyophis caecilian")],
                       "Reptiles, birds and mammals": [("Chelone", "Chelonia green turtle"), ("Testudo", "Testudo tortoise"), ("Chameleon", "chameleon"), ("Calotes", "Calotes garden lizard"), ("Crocodilus", "Crocodylus crocodile"), ("Alligator", "Alligator"), ("Hemidactylus", "Hemidactylus wall lizard"), ("Naja", "Naja cobra"), ("Vipera", "Vipera viper"), ("Corvus", "Corvus crow"), ("Columba", "Columba pigeon"), ("Psittacula", "Psittacula parrot"), ("Struthio", "Struthio ostrich"), ("Pavo", "Pavo peacock"), ("Aptenodytes", "Aptenodytes penguin"), ("Neophron", "Neophron vulture"), ("Ornithorhynchus", "Ornithorhynchus platypus"), ("Macropus", "Macropus kangaroo"), ("Pteropus", "Pteropus flying fox"), ("Camelus", "Camelus camel"), ("Macaca", "Macaca monkey"), ("Delphinus", "Delphinus dolphin"), ("Balaenoptera", "Balaenoptera blue whale"), ("Panthera tigris", "Panthera tigris"), ("Felis", "Felis catus cat")]},
    "Structural Organisation in Animals": {"Tissues": [("Squamous epithelium", "simple squamous epithelium micrograph"), ("Cuboidal epithelium", "simple cuboidal epithelium micrograph"), ("Columnar epithelium", "simple columnar epithelium micrograph"), ("Ciliated epithelium", "ciliated epithelium micrograph"), ("Skeletal muscle", "skeletal muscle tissue micrograph"), ("Smooth muscle", "smooth muscle tissue micrograph"), ("Cardiac muscle", "cardiac muscle tissue micrograph"), ("Cartilage", "hyaline cartilage micrograph"), ("Bone", "compact bone micrograph"), ("Adipose tissue", "adipose tissue micrograph")]},
    "Body Fluids and Circulation": {"Blood cells": [("Neutrophils", "neutrophil blood smear"), ("Eosinophils", "eosinophil blood smear"), ("Basophils", "basophil blood smear"), ("Lymphocytes", "lymphocyte blood smear"), ("Monocytes", "monocyte blood smear"), ("Erythrocytes", "red blood cells micrograph"), ("Platelets", "platelets blood smear")]},
    "Locomotion and Movement": {"Joints": [("Ball and socket joint", "ball and socket joint"), ("Hinge joint", "hinge joint"), ("Pivot joint", "pivot joint"), ("Gliding joint", "gliding joint"), ("Saddle joint", "saddle joint")]},
    "Reproductive Health": {"Contraceptives": [("Copper releasing IUDs", "copper IUD"), ("Condoms", "condom"), ("Oral pills", "oral contraceptive pills"), ("Diaphragms", "contraceptive diaphragm"), ("Implants", "contraceptive implant"), ("Lippes loop", "Lippes loop")]},
    "Evolution": {"Examples": [("Archaeopteryx", "Archaeopteryx fossil"), ("Peppered moth", "Biston betularia peppered moth"), ("Darwin's finches", "Darwin's finches"), ("Tasmanian wolf", "thylacine"), ("Australopithecines", "Australopithecus skull"), ("Homo habilis", "Homo habilis skull"), ("Homo erectus", "Homo erectus skull"), ("Neanderthal man", "Neanderthal skull"), ("Dinosaurs", "dinosaur fossil skeleton")]},
    "Human Health and Disease": {"Pathogens": [("Plasmodium", "Plasmodium falciparum blood smear"), ("Entamoeba histolytica", "Entamoeba histolytica"), ("Ascaris", "Ascaris lumbricoides"), ("Wuchereria", "Wuchereria bancrofti"), ("Trichophyton", "Trichophyton"), ("Salmonella typhi", "Salmonella typhi"), ("Streptococcus pneumoniae", "Streptococcus pneumoniae"), ("Microsporum", "Microsporum")],
                                 "Plants giving drugs": [("Papaver somniferum", "Papaver somniferum"), ("Cannabis sativa", "Cannabis sativa"), ("Erythroxylum coca", "Erythroxylum coca"), ("Atropa belladona", "Atropa belladonna"), ("Datura", "Datura flower")]},
    "Biotechnology: Principles and Processes": {"Tools": [("Gel electrophoresis", "agarose gel electrophoresis DNA bands"), ("Bioreactors", "bioreactor"), ("Agrobacterium tumefaciens", "crown gall Agrobacterium"), ("Escherichia coli", "Escherichia coli electron micrograph"), ("Thermus aquaticus", "Thermus aquaticus")]},
    "Biotechnology and its Applications": {"Examples": [("Bt cotton", "Bt cotton"), ("Meloidegyne incognitia", "Meloidogyne root knot nematode galls"), ("Bacillus thuringiensis", "Bacillus thuringiensis"), ("Tobacco", "tobacco plant Nicotiana")]},
}


# 13 Dec: more photo groups for the chapters with few pictures (each name is still checked against the chapter's NCERT
# text before it is used; a second entry with the same name is another search for it).
_MORE = {
    "Cell Cycle and Cell Division": {"Stages of mitosis": [("Prophase", "onion root tip prophase"), ("Metaphase", "onion root tip metaphase"),
                                                           ("Anaphase", "onion root tip anaphase"), ("Telophase", "onion root tip telophase"),
                                                           ("Interphase", "interphase nucleus onion root tip")]},
    "Human Reproduction": {"Gametes and the early embryo": [("Sperm", "human spermatozoa micrograph"), ("Ovum", "human oocyte micrograph"),
                                                            ("Morula", "morula embryo"), ("Blastocyst", "human blastocyst"), ("Zygote", "human zygote pronuclei")]},
    "Plant Growth and Development": {"What the picture shows": [("Heterophylly", "heterophylly leaves"), ("Bolting", "cabbage bolting flower stalk"),
                                                                ("Germination", "seed germination seedling"), ("Parthenocarpy", "seedless fruit parthenocarpic"),
                                                                ("Apical dominance", "apical dominance plant")]},
    "Biomolecules": {"Molecules (models)": [("Glucose", "glucose molecule ball and stick"), ("Fructose", "fructose molecule ball and stick"),
                                             ("Glycine", "glycine molecule ball and stick"), ("Alanine", "alanine molecule ball and stick"),
                                             ("Cholesterol", "cholesterol molecule ball and stick"), ("Adenine", "adenine molecule ball and stick"),
                                             ("Sucrose", "sucrose molecule ball and stick"), ("Ribose", "ribose molecule ball and stick")]},
    "Molecular Basis of Inheritance": {"Molecules (models)": [("DNA", "DNA double helix model"), ("tRNA", "transfer RNA structure model"),
                                                               ("Nucleosome", "nucleosome structure model"), ("Ribosome", "ribosome structure model")]},
    "Structural Organisation in Animals": {"Frog": [("Rana tigrina", "Hoplobatrachus tigerinus")]},
    "Ecosystem": {"Ecosystems": [("Pond", "freshwater pond ecosystem"), ("Grassland", "grassland ecosystem"), ("Forest", "tropical forest")]},
}
for _ch, _groups in _MORE.items():
    for _g, _entries in _groups.items():
        GROUPS.setdefault(_ch, {}).setdefault(_g, []).extend(_entries)


# 13 Dec (2): the chapters still under half. Things NCERT names in the chapter that a photo shows plainly; the card asks
# "Which of these is shown in the picture?" with the group's other names as options (NEET's own picture questions).
_MORE2 = {
    "Morphology of Flowering Plants": {
        "Modified roots": [("Prop roots", "banyan prop roots"), ("Stilt roots", "maize stilt roots"), ("Pneumatophores", "mangrove pneumatophores"),
                           ("Tap root", "carrot tap root"), ("Fibrous roots", "fibrous root system grass")],
        "Modified stems": [("Tendrils", "cucumber tendril"), ("Thorns", "bougainvillea thorns"), ("Rhizome", "ginger rhizome"),
                           ("Tuber", "potato tuber sprouting"), ("Bulb", "onion bulb cut"), ("Runner", "strawberry runners"), ("Offset", "water hyacinth offsets")],
        "Modified leaves": [("Spines", "cactus spines"), ("Pitcher plant", "Nepenthes pitcher"), ("Venus fly trap", "Dionaea muscipula")],
        "Fruits": [("Drupe", "mango drupe cut"), ("Coconut", "coconut fruit cut"), ("Parthenocarpic fruit", "banana fruit cross section")],
    },
    "Principles of Inheritance and Variation": {
        "Traits Mendel studied in the pea": [("Round seed", "round pea seeds"), ("Wrinkled seed", "wrinkled pea seeds"),
                                             ("Green pod", "green pea pod"), ("Yellow pod", "yellow pea pod"), ("Violet flower", "Pisum sativum purple flower"),
                                             ("White flower", "Pisum sativum white flower")],
        "Organisms in the chapter": [("Drosophila melanogaster", "Drosophila melanogaster fruit fly"), ("Snapdragon", "Antirrhinum majus flowers"),
                                     ("Garden pea", "Pisum sativum plant")],
    },
    "Human Health and Disease": {
        "Pathogens and vectors": [("Plasmodium", "Plasmodium falciparum blood smear"), ("Entamoeba histolytica", "Entamoeba histolytica"),
                                  ("Ascaris", "Ascaris lumbricoides"), ("Wuchereria", "Wuchereria bancrofti"), ("Salmonella typhi", "Salmonella typhi"),
                                  ("Anopheles", "Anopheles mosquito"), ("Aedes", "Aedes aegypti"), ("Culex", "Culex mosquito"),
                                  ("Trichophyton", "Trichophyton"), ("Microsporum", "Microsporum"), ("Epidermophyton", "Epidermophyton")],
        "Plants that give drugs": [("Papaver somniferum", "Papaver somniferum"), ("Cannabis sativa", "Cannabis sativa"), ("Erythroxylum coca", "Erythroxylum coca"),
                                   ("Datura", "Datura stramonium"), ("Atropa belladonna", "Atropa belladonna")],
    },
    "Microbes in Human Welfare": {
        "Microbes people use": [("Lactobacillus", "Lactobacillus micrograph"), ("Saccharomyces cerevisiae", "Saccharomyces cerevisiae"),
                                ("Propionibacterium", "Propionibacterium freudenreichii"), ("Penicillium notatum", "Penicillium notatum"),
                                ("Aspergillus niger", "Aspergillus niger"), ("Acetobacter aceti", "Acetobacter aceti"), ("Clostridium butylicum", "Clostridium"),
                                ("Trichoderma polysporum", "Trichoderma"), ("Monascus purpureus", "Monascus purpureus"), ("Rhizobium", "Rhizobium root nodules"),
                                ("Anabaena", "Anabaena"), ("Nostoc", "Nostoc colony"), ("Glomus", "Glomus mycorrhiza"), ("Methanobacterium", "Methanobacterium")],
        "Foods made with microbes": [("Swiss cheese", "Swiss cheese holes"), ("Curd", "curd yoghurt bowl"), ("Idli", "idli"), ("Dosa", "dosa"), ("Roquefort cheese", "Roquefort cheese")],
    },
    "Reproductive Health": {
        "Methods of contraception": [("Copper T", "copper IUD"), ("Multiload 375", "Multiload IUD"), ("Condoms", "condom"), ("Oral pills", "oral contraceptive pills"),
                                     ("Diaphragm", "contraceptive diaphragm"), ("Cervical cap", "cervical cap contraceptive"), ("Implants", "contraceptive implant arm"),
                                     ("Lippes loop", "Lippes loop")],
    },
    "Evolution": {
        "Evidence of evolution": [("Archaeopteryx", "Archaeopteryx fossil"), ("Darwin's finches", "Darwin's finches"), ("Peppered moth", "Biston betularia"),
                                  ("Coelacanth", "coelacanth Latimeria"), ("Ichthyosaurs", "Ichthyosaurus fossil"), ("Tyrannosaurus rex", "Tyrannosaurus rex skeleton"),
                                  ("Dryopithecus", "Dryopithecus"), ("Homo habilis", "Homo habilis skull"), ("Homo erectus", "Homo erectus skull"),
                                  ("Neanderthal man", "Neanderthal skull"), ("Sweet potato", "sweet potato root"), ("Potato", "potato tuber")],
        "Australian marsupials": [("Kangaroo", "kangaroo"), ("Koala", "koala"), ("Tasmanian wolf", "thylacine"), ("Wombat", "wombat"),
                                  ("Bandicoot", "bandicoot"), ("Sugar glider", "sugar glider"), ("Marsupial mole", "marsupial mole")],
    },
    "Biodiversity and Conservation": {
        "Extinct and threatened": [("Dodo", "dodo bird"), ("Quagga", "quagga"), ("Thylacine", "thylacine"), ("Steller's sea cow", "Steller's sea cow"),
                                   ("Nile perch", "Nile perch Lates niloticus"), ("Parthenium", "Parthenium hysterophorus"), ("Lantana", "Lantana camara"),
                                   ("Eichhornia", "Eichhornia crassipes water hyacinth"), ("Clarias gariepinus", "Clarias gariepinus"), ("Passenger pigeon", "passenger pigeon")],
    },
    "Organisms and Populations": {
        "Adaptations and interactions": [("Opuntia", "Opuntia cactus"), ("Kangaroo rat", "kangaroo rat Dipodomys"), ("Cuscuta", "Cuscuta dodder"),
                                         ("Cuckoo", "cuckoo bird"), ("Ophrys", "Ophrys orchid"), ("Lichens", "lichen on rock"), ("Barnacles", "barnacles on rock"),
                                         ("Cattle egret", "cattle egret with cattle"), ("Clown fish", "clownfish sea anemone"), ("Monarch butterfly", "monarch butterfly"),
                                         ("Mycorrhizae", "mycorrhiza roots"), ("Calotropis", "Calotropis procera"), ("Cactoblastis", "Cactoblastis cactorum")],
    },
    "Biotechnology and its Applications": {
        "Organisms in the chapter": [("Bacillus thuringiensis", "Bacillus thuringiensis"), ("Meloidogyne incognita", "Meloidogyne incognita root knot"),
                                     ("Agrobacterium tumefaciens", "crown gall Agrobacterium"), ("Cotton", "cotton boll plant"), ("Tobacco", "Nicotiana tabacum plant")],
    },
    "Neural Control and Coordination": {
        "Under the microscope": [("Neuron", "multipolar neuron micrograph"), ("Myelin sheath", "myelinated axon electron micrograph"),
                                 ("Synapse", "synapse electron micrograph"), ("Spinal cord", "spinal cord cross section histology")],
    },
    "Plant Growth and Development": {
        "Seed germination": [("Epigeal germination", "bean seedling germination"), ("Hypogeal germination", "pea seedling germination")],
    },
}
for _ch, _groups in _MORE2.items():
    for _g, _entries in _groups.items():
        GROUPS.setdefault(_ch, {}).setdefault(_g, []).extend(_entries)
