import openmc
import numpy as np

###############################################################################
#                      Simulation Input File Parameters
###############################################################################

# OpenMC simulation parameters
batches = 10
particles = int(1e5)

###############################################################################
#                 Exporting to OpenMC materials.xml file
###############################################################################

# Instantiate some Materials and register the appropriate Nuclides
tungsten = openmc.Material(material_id=1, name='tungsten')
tungsten.set_density('g/cm3',19.3)
tungsten.add_element('W', 1)

structure = openmc.Material(material_id=2, name='structure')
structure.set_density('g/cm3',6.05) 
structure.add_element('V', 1.)
structure.add_element('Cr', 4.)
structure.add_element('Ti', 4.)

breeder_enrich  = 7.5  # wt%

blanket = openmc.Material(material_id=3, name='blanket')
blanket.set_density('g/cm3', 1.94)
blanket.add_elements_from_formula('F4Li2Be', 'ao', 
                                               enrichment_target='Li6', 
                                               enrichment_type='wo', 
                                               enrichment=breeder_enrich)
tungsten.color  = 'darkgray'
structure.color = 'seagreen'
blanket.color   = 'royalblue'

# Instantiate a Materials collection and export to XML
materials_file = openmc.Materials([tungsten, structure, blanket])
materials_file.export_to_xml()


###############################################################################
#                 Exporting to OpenMC geometry.xml file
###############################################################################
P_inner =  300 # cm - plasma inner boundary
P_outer =  500 # cm - plasma outer boundary
FW  =   0.2  # cm - first wall
ST1 =   1.0  # cm - structural region 1
BR1 =   2.0  # cm -   breeding region 1
ST2 =   3.0  # cm - structural region 2
BR2 = 100.0  # cm -   breeding region 2
ST3 =   3.0  # cm - structural region 3

#_____________OUTER__________
O_plasma = openmc.ZCylinder(surface_id=4, x0=0, y0=0, r=P_outer)
O_fw = openmc.ZCylinder(surface_id=5, x0=0, y0=0, r=P_outer + FW)
O_st1 = openmc.ZCylinder(surface_id=6, x0=0, y0=0, r=P_outer + FW + ST1)
O_br1= openmc.ZCylinder(surface_id=7, x0=0, y0=0, r=P_outer + FW + ST1 + BR1)
O_st2 = openmc.ZCylinder(surface_id=8, x0=0, y0=0, r=P_outer + FW + ST1 + BR1 + ST2)
O_br2= openmc.ZCylinder(surface_id=9, x0=0, y0=0, r=P_outer + FW + ST1 + BR1 + ST2 + BR2)
O_st3 = openmc.ZCylinder(surface_id=10, x0=0, y0=0, r=P_outer + FW + ST1 + BR1 + ST2 + BR2 + ST3)

#_____________INNER___________
I_plasma = openmc.ZCylinder(surface_id=11, x0=0, y0=0, r=P_inner)
I_fw = openmc.ZCylinder(surface_id=12, x0=0, y0=0, r=P_inner - FW)
I_st1 = openmc.ZCylinder(surface_id=13, x0=0, y0=0, r=P_inner - FW - ST1)
I_br1= openmc.ZCylinder(surface_id=14, x0=0, y0=0, r=P_inner - FW - ST1 - BR1)
I_st2 = openmc.ZCylinder(surface_id=15, x0=0, y0=0, r=P_inner - FW - ST1 - BR1 - ST2)
I_br2= openmc.ZCylinder(surface_id=16, x0=0, y0=0, r=P_inner - FW - ST1 - BR1 - ST2 - BR2)
I_st3 = openmc.ZCylinder(surface_id=17, x0=0, y0=0, r=P_inner - FW - ST1 - BR1 - ST2 - BR2 - ST3)

# Add boundary surfaces
outer_cylinder = openmc.ZCylinder(r=P_outer + FW + ST1 + BR1 + ST2 + BR2 + ST3 + 30, boundary_type='vacuum')
top_plane      = openmc.ZPlane(z0=170, boundary_type='vacuum')
bottom_plane   = openmc.ZPlane(z0=-170, boundary_type='vacuum')

# Instantiate Cells
cell_plasma   = openmc.Cell(cell_id=10, region= +I_plasma  & -O_plasma)
cell_plasma.importance = {'neutron':1}
cell_I_fw   = openmc.Cell(cell_id=11, region= +I_fw  & -I_plasma , fill=tungsten) 
cell_I_st1  = openmc.Cell(cell_id=21, region= +I_st1  & -I_fw , fill=structure)
cell_I_br1  = openmc.Cell(cell_id=31, region= +I_br1 & -I_st1 , fill=blanket)
cell_I_st2  = openmc.Cell(cell_id=22, region= +I_st2 & -I_br1 , fill=structure)
cell_I_br2  = openmc.Cell(cell_id=32, region= +I_br2 & -I_st2 , fill=blanket)
cell_I_st3  = openmc.Cell(cell_id=23, region= +I_st3 & -I_br2 , fill=structure) 

cell_O_fw   = openmc.Cell(cell_id=12, region= +O_plasma & -O_fw, fill=tungsten) 
cell_O_st1  = openmc.Cell(cell_id=24, region= +O_fw & -O_st1, fill=structure)
cell_O_br1  = openmc.Cell(cell_id=33, region= +O_st1 & -O_br1, fill=blanket)
cell_O_st2  = openmc.Cell(cell_id=25, region= +O_br1 & -O_st2, fill=structure)
cell_O_br2  = openmc.Cell(cell_id=34, region= +O_st2 & -O_br2, fill=blanket)
cell_O_st3  = openmc.Cell(cell_id=26, region= +O_br2 & -O_st3, fill=structure) 

cell_void_O = openmc.Cell(cell_id=98, region= +O_st3 & -outer_cylinder & +bottom_plane & -top_plane) # fill=self.air
cell_void_O.importance = {'neutron':0}
cell_void_I = openmc.Cell(cell_id=99, region= -I_st3 & +bottom_plane & -top_plane)
cell_void_I.importance = {'neutron':0}

cells = [
    cell_plasma,
    cell_I_fw, cell_I_st1, cell_I_br1, cell_I_st2, cell_I_br2, cell_I_st3,
    cell_O_fw, cell_O_st1, cell_O_br1, cell_O_st2, cell_O_br2, cell_O_st3,
    cell_void_O, cell_void_I
]
geometry_file = openmc.Geometry(openmc.Universe(cells=cells))

###############################################################################
#                   Exporting to OpenMC settings.xml file
###############################################################################

# Instantiate a Settings object, set all runtime parameters, and export to XML
settings_file = openmc.Settings()
settings_file.batches = batches
settings_file.particles = particles
settings_file.trigger_active = True
settings_file.trigger_max_batches = 100

settings_file.run_mode = 'fixed source'
source = openmc.IndependentSource()
source.space = openmc.stats.CylindricalIndependent(
                                r=openmc.stats.Discrete([400], [1.0]),  # r = R0 major radius [cm]
                            phi=openmc.stats.Uniform(0.0, 2*np.pi)   ,  # phi = 0 to 2pi
                                z=openmc.stats.Discrete([0.0], [1.0])   ) # z   = 0
                                                    
source.particle = 'neutron'
source.energy   = openmc.stats.Discrete([14.0e6], [1.0])  # 14 MeV
source.angle    = openmc.stats.Isotropic()
settings_file.source = source
settings_file.export_to_xml()

# TALLIES

cell_filter = openmc.CellFilter([cell_I_br1, cell_I_br2, cell_O_br1, cell_O_br2])
tbr_tally = openmc.Tally(name='TBR', tally_id=100)
tbr_tally.filters = [cell_filter]
tbr_tally.scores = ['H3-production']  
tallies_file = openmc.Tallies([tbr_tally])

###############################################################################
#                   Exporting to OpenMC plots.xml file
###############################################################################
r_max = P_outer + FW + ST1 + BR1 + ST2 + BR2 + ST3 + 10.0
plot = openmc.Plot(plot_id=1)
plot.origin = (0.0, 0.0, 0.0)
plot.basis  = 'xy'
plot.width  = (2*r_max, 2*r_max)
plot.pixels = (1000, 1000)
plot.color_by = 'material'
plot_file = openmc.Plots([plot])
plot_file.export_to_xml()


model = openmc.model.Model(geometry_file, materials_file, settings_file, tallies_file)
model.export_to_model_xml()

openmc.plot_geometry()

openmc.run()

