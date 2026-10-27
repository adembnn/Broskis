"""Finish the two ticket #13 arena source scenes.

Edits only the saved working copy of the Gym and creates a separate underground
Blender scene. Run with Blender 5: blender --background --python this_file.py
"""
import bpy, math, os
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
GYM = os.path.join(HERE, 'gym-mcp-copy-2026-10-27.blend')
UNDERGROUND = os.path.join(HERE, 'underground.blend')
OUT = os.path.join(HERE, 'out')
os.makedirs(OUT, exist_ok=True)

def mat(name, color, rough=0.82, emit=0.0):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color=(*color,1); m.use_nodes=True
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(*color,1); p.inputs['Roughness'].default_value=rough
    if emit:
        p.inputs['Emission Color'].default_value=(*color,1); p.inputs['Emission Strength'].default_value=emit
    m['base_hex']='#%02X%02X%02X'%tuple(round(c*255) for c in color)
    return m

def cube(name, loc, size, material, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o=bpy.context.object
    o.name=name; o.dimensions=size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material: o.data.materials.append(material)
    if bevel:
        mod=o.modifiers.new('soft edge','BEVEL'); mod.width=bevel; mod.segments=1
        o.modifiers.new('weighted normals','WEIGHTED_NORMAL')
    return o

def cylinder(name, loc, radius, depth, material, vertices=12, axis='Z'):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc)
    o=bpy.context.object; o.name=name
    if axis=='Y': o.rotation_euler[0]=math.pi/2
    if axis=='X': o.rotation_euler[1]=math.pi/2
    if material: o.data.materials.append(material)
    return o

def text_obj(name, body, loc, size, material, rot=(0,0,0), align='CENTER'):
    c=bpy.data.curves.new(name,'FONT'); c.body=body; c.size=size; c.align_x=align; c.extrude=.003
    o=bpy.data.objects.new(name,c); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=rot
    if material: o.data.materials.append(material)
    return o

def gym_additions():
    bpy.ops.wm.open_mainfile(filepath=GYM)
    sc=bpy.data.scenes.get('Gym') or bpy.context.scene
    bpy.context.window.scene=sc
    for o in list(sc.objects):
        if o.name.startswith(('static_court_','static_entry_','static_checkin_','static_floor_wayfinding','static_queue_','static_exit_','static_broadcast_','static_console_','static_speaker_','static_event_notice','break_roadcase','phys_aisle_barrier','roadcase_','aisle_barrier_')):
            bpy.data.objects.remove(o, do_unlink=True)
    ink=mat('Add_ink',(0.169,.114,.078)); kraft=mat('Add_kraft',(.77,.60,.42)); paper=mat('Add_paper',(.95,.89,.76))
    red=mat('Add_red',(.88,.27,.17)); blue=mat('Add_blue',(.18,.49,.88)); steel=mat('Add_steel',(.36,.39,.4)); glow=mat('Add_exit_glow',(.98,.66,.22),.5,1.5)
    # Perimeter markings around the elevated event platform, leaving the center clear.
    line=.065
    for x in (-14,14): cube('static_court_sideline',(x,0,.035),(line,15,.025),paper)
    for y in (-7.5,7.5): cube('static_court_endline',(0,y,.035),(28,line,.025),paper)
    for x in (-14,14):
        cube('static_court_key',(x/2,0,.036),(7,line,.025),paper)
        cube('static_court_key_edge',(x/2,0,.036),(line,6,.025),paper)
    # Event entrance: a deliberately temporary curtain tunnel and ticket/check-in desk.
    for x in (-5.1,5.1):
        cylinder('static_entry_upright',(x,-13.6,2.3),.09,4.6,steel)
        cylinder('static_entry_base',(x,-13.6,.12),.42,.18,steel)
    cube('static_entry_header',(0,-13.6,4.45),(10.3,.22,.38),ink,.06)
    text_obj('static_entry_title','WRESTLING NIGHT',(0,-13.74,4.35),.32,paper,(math.pi/2,0,0))
    for x in (-4.8,4.8): cube('static_entry_curtain',(x,-13.3,2.55),(.65,.18,3.55),red,.05)
    # Check-in trestle, paper wristbands and directional floor arrows.
    cube('static_checkin_table',(7.6,-11.8,1.05),(3.2,1.15,.18),kraft,.06)
    for x in (6.35,8.85):
        for y in (-12.15,-11.45): cube('static_checkin_leg',(x,y,.52),(.09,.09,1.05),steel)
    cube('static_checkin_sign',(7.6,-12.15,2.05),(2.2,.1,.72),ink,.04)
    text_obj('static_checkin_text','CHECK IN',(7.6,-12.22,1.95),.22,paper,(math.pi/2,0,0))
    for x in (3.1,4.15,5.2):
        cube('static_floor_wayfinding',(x,-10.2,.04),(.45,.85,.025),red)
    # Narrow, freestanding crowd-control queue rails: perimeter only, away from spawn lanes.
    for y in (-12.8,-10.3):
        for x in (-13.5,-11,11,13.5): cylinder('static_queue_post',(x,y,1.0),.065,2,steel)
        for a,b in ((-13.5,-11),(11,13.5)):
            cube('static_queue_rail',((a+b)/2,y,1.3),(b-a,.07,.08),red,.025)
    # Exit doors, lit signs and tactile push bars on the two side walls.
    for side in (-1,1):
        x=side*17.9
        cube('static_exit_door',(x,0,2.0),(.24,2.35,4.0),steel,.05)
        cube('static_exit_pushbar',(x-side*.17,0,1.45),(.12,1.15,.1),paper,.03)
        cube('static_exit_sign',(x-side*.2,0,4.55),(.12,1.3,.4),glow,.04)
        text_obj('static_exit_label','EXIT',(x-side*.28,0,4.47),.22,ink,(math.pi/2,0,math.pi/2))
    # More intentional event broadcast kit behind the judges, all small enough to read as dressing.
    cube('static_broadcast_case',(-5.2,-9.55,.55),(1.4,.85,1.1),ink,.08)
    cube('static_broadcast_console',(-5.2,-9.45,1.16),(1.25,.55,.12),steel,.04)
    for i,c in enumerate((red,blue,glow)):
        cylinder('static_console_indicator',(-5.6+i*.38,-9.15,1.24),.055,.025,c,10)
    for x in (-11,11):
        cube('static_speaker_stack',(x,-8.2,1.8),(1.2,.8,3.6),ink,.08)
        for z in (.65,1.5,2.5):
            cylinder('static_speaker_cone',(x,-7.76,z),.32,.08,steel,16,'Y')
    # Hand-lettered event notices and a simple printed schedule, with no invented school identity.
    for x,y,angle,label,small in [(-17.7,-8,-math.pi/2,'TONIGHT','DOORS 6:30  •  FIRST BOUT 7:00'),(17.7,8,math.pi/2,'MATCH CARD','3 BOUTS  •  ONE MAIN EVENT')]:
        cube('static_event_notice',(x,y,4.0),(.12,3.6,2.25),paper,.04)
        text_obj('static_event_notice_title',label,(x+(-.08 if x<0 else .08),y,4.45),.33,ink,(math.pi/2,0,angle))
        text_obj('static_event_notice_copy',small,(x+(-.09 if x<0 else .09),y,3.75),.12,ink,(math.pi/2,0,angle))
    # Gameplay dressing: pushable fight-night road cases and light barricades form two
    # asymmetric side routes around the raised ring; the center jump lanes stay clear.
    for side,y in [(-1,-1.8),(1,1.8)]:
        loc=(side*10.0,y,.58); parts=[]
        parts.append(cube('break_roadcase',(loc[0],loc[1],loc[2]),(1.45,1.0,1.12),ink,.08))
        for dx in (-.63,.63):
            for dy in (-.42,.42):
                parts.append(cube('roadcase_corner',(loc[0]+dx,loc[1]+dy,loc[2]),(.12,.12,1.0),steel,.025))
        for z in (.28,.78): parts.append(cube('roadcase_tape',(loc[0],loc[1]-.51,loc[2]- .58+z),(.92,.035,.06),kraft,.01))
        for dx in (-.46,.46):
            parts.append(cylinder('roadcase_wheel',(loc[0]+dx,loc[1]+.43,.13),.13,.12,ink,10,'Y'))
        root=bpy.data.objects.new('break_roadcase_'+('west' if side<0 else 'east'),None); sc.collection.objects.link(root); root.location=loc; root['mass']=18.0; root['collider']='box'
        for p in parts: p.parent=root; p.matrix_parent_inverse=root.matrix_world.inverted()
    for side,y in [(-1,2.0),(1,-2.0)]:
        loc=(side*11.0,y,0.0); parts=[]
        for dx in (-1.05,1.05):
            parts.append(cube('aisle_barrier_foot',(loc[0]+dx,loc[1],.10),(.28,1.15,.18),steel,.04))
            parts.append(cube('aisle_barrier_leg',(loc[0]+dx,loc[1],.64),(.10,.12,1.12),steel,.025))
        parts.append(cube('aisle_barrier_top',(loc[0],loc[1],1.18),(2.25,.14,.14),kraft,.03))
        for dx in (-.68,0,.68): parts.append(cube('aisle_barrier_panel',(loc[0]+dx,loc[1],.76),(.46,.09,.58),red if dx!=0 else paper,.025))
        root=bpy.data.objects.new('phys_aisle_barrier_'+('west' if side<0 else 'east'),None); sc.collection.objects.link(root); root.location=loc; root['mass']=8.0; root['collider']='box'
        for p in parts: p.parent=root; p.matrix_parent_inverse=root.matrix_world.inverted()
    # Keep additions organized for inspection while preserving export naming conventions.
    collection=bpy.data.collections.get('Ticket13_Additions') or bpy.data.collections.new('Ticket13_Additions')
    if collection.name not in [c.name for c in sc.collection.children]: sc.collection.children.link(collection)
    for o in list(sc.objects):
        if o.name.startswith(('static_court_','static_entry_','static_checkin_','static_floor_wayfinding','static_queue_','static_exit_','static_broadcast_','static_console_','static_speaker_','static_event_notice','break_roadcase','phys_aisle_barrier','roadcase_','aisle_barrier_')):
            for c in list(o.users_collection): c.objects.unlink(o)
            collection.objects.link(o)
    sc.render.resolution_x=1600; sc.render.resolution_y=900; sc.render.resolution_percentage=60
    bpy.ops.wm.save_as_mainfile(filepath=GYM)
    print('GYM_SAVED',GYM,'objects',len(sc.objects))

def underground_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene; sc.name='Underground'
    sc.render.engine='CYCLES' if 'CYCLES' in [x.identifier for x in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else sc.render.engine
    sc.render.resolution_x=1600; sc.render.resolution_y=1000; sc.render.resolution_percentage=75
    sc.world=bpy.data.worlds.new('Underground dark world')
    sc.world.color=(.045,.038,.033)
    concrete=mat('Concrete',(.30,.29,.27)); brick=mat('Old brick',(.37,.21,.16)); ink=mat('Ink',(.10,.075,.06)); wood=mat('Crate wood',(.48,.31,.18)); paper=mat('Warm paper',(.88,.77,.58)); rust=mat('Rust red',(.55,.16,.10)); steel=mat('Worn steel',(.28,.31,.30)); lamp=mat('Work light',(.98,.58,.2),.4,2.0); chalk=mat('Chalk',(.72,.68,.58))
    # Basement room, 22 x 16 m; 6 m walls. Geometry is Z-up in Blender.
    cube('static_floor',(0,0,-.18),(22,.36,16),concrete)
    for y in (-8.25,8.25): cube('static_brick_wall',(0,y,3),(22.5,.5,6),brick)
    for x in (-11.25,11.25): cube('static_brick_wall',(x,0,3),(.5,16,6),brick)
    # Concrete lower band and upper horizontal service lintel on all sides.
    for y in (-7.97,7.97):
        cube('static_concrete_course',(0,y,.72),(22,.08,1.35),concrete)
        cube('static_service_lintel',(0,y,5.45),(22,.14,.18),steel)
    for x in (-10.97,10.97): cube('static_concrete_course',(x,0,.72),(.08,16,1.35),concrete)
    # Structural ceiling beams and exposed service pipework.
    for y in (-6,6): cube('static_ceiling_beam',(0,y,5.8),(22,.2,.24),ink)
    for y in (-5.6,5.6):
        cylinder('static_pipe',(0,y,5.35),.085,21,steel,12,'X')
        for x in (-9,-5,-1,3,7): cube('static_pipe_hanger',(x,y,5.62),(.06,.07,.55),steel)
    # Sealed service door and its hand-painted clandestine event sign on the south wall.
    cube('static_service_door',(0,-7.88,2.1),(2.6,.12,4.2),ink,.04)
    for x in (-1.17,1.17): cube('static_door_brace',(x,-7.78,2.1),(.09,.09,3.9),steel)
    cube('static_private_sign',(0,-7.72,4.65),(3.6,.1,.68),paper,.04)
    text_obj('static_private_sign_text','PRIVATE  •  CREW ONLY',(0,-7.79,4.53),.21,ink,(math.pi/2,0,0))
    cube('static_event_poster',(-4.1,-7.77,3.7),(1.55,.06,1.9),paper,.025)
    text_obj('static_event_poster_title','AFTER HOURS',( -4.1,-7.83,4.12),.19,rust,(math.pi/2,0,0))
    text_obj('static_event_poster_copy','FIGHT NIGHT  /  NO OFFICIALS',(-4.1,-7.84,3.7),.085,ink,(math.pi/2,0,0))
    # Four industrial practicals, warm pools of light and visible cages.
    for x,y in [(-8,-5),(8,-5),(-8,5),(8,5)]:
        cube('static_lamp_cage',(x,y,5.22),(.65,.65,.18),steel,.04)
        cylinder('static_lamp_bulb',(x,y,5.08),.22,.18,lamp,12)
        ld=bpy.data.lights.new('amber practical','POINT'); lo=bpy.data.objects.new('light_amber',ld); sc.collection.objects.link(lo); lo.location=(x,y,4.85); ld.energy=500; ld.color=(1.0,.58,.28); ld.shadow_soft_size=2.0
    # The crowd is kept on the long walls; sightlines and a 10 x 8 central fighting lane stay open.
    for side in (-1,1):
        y=side*6.15
        for row in range(2):
            z=.55+row*.5; yy=y-side*row*.48
            cube('static_audience_bench',(0,yy,z),(9.2,.52,.22),wood,.06)
            for x in (-4.2,-2.1,0,2.1,4.2): cube('static_bench_bracket',(x,yy,z-.3),(.08,.12,.48),steel)
        # Faded painted lane stripe marks the audience edge.
        cube('static_boundary_chalk',(0,side*4.95,.025),(10,.045,.02),chalk)
    # Tagged movable/destructible clutter, explicitly staged outside spawn-to-spawn lanes.
    for name,loc,size,mass in [('phys_crate_west',(-8.8,-3.7,.45),(1.2,.9,.9),28),('phys_crate_east',(8.8,3.7,.45),(1.2,.9,.9),28),('break_crate_west',(-8.4,4.3,.4),(.9,.8,.8),18),('break_crate_east',(8.4,-4.3,.4),(.9,.8,.8),18)]:
        parts=[cube(name,loc,size,wood,.04)]
        # Stencilled slats make otherwise plain cubes read as used shipping crates.
        for zoff in (-.23,0,.23): parts.append(cube('static_crate_slats',(loc[0],loc[1]-size[1]/2-.012,loc[2]+zoff),(size[0]*.84,.025,.035),paper))
        root=bpy.data.objects.new(name+'_root',None); sc.collection.objects.link(root); root.location=loc; root['mass']=mass; root['collider']='box'
        for p in parts: p.parent=root; p.matrix_parent_inverse=root.matrix_world.inverted()
    # Knockable folding chairs at oblique corners, no obstacle in the player entry line.
    for name,loc,seat in [('phys_chair_west',(-7.5,1.7,.47),rust),('phys_chair_east',(7.5,-1.7,.47),steel)]:
        parts=[cube(name,loc,(.55,.5,.09),seat,.025)]
        for dx in (-.21,.21):
            for dy in (-.18,.18): parts.append(cube('static_chair_leg',(loc[0]+dx,loc[1]+dy,.23),(.035,.035,.48),steel))
        parts.append(cube('static_chair_back',(loc[0],loc[1]+.23,.75),(.55,.07,.5),seat,.025))
        root=bpy.data.objects.new(name+'_root',None); sc.collection.objects.link(root); root.location=loc; root['mass']=5.5; root['collider']='box'
        for p in parts: p.parent=root; p.matrix_parent_inverse=root.matrix_world.inverted()
    # Power distribution, spool and carefully routed cables along perimeter.
    cube('static_power_box',(-10.65,0,1.35),(.35,.9,1.25),steel,.04)
    for z in (.92,1.17,1.42): cylinder('static_power_indicator',(-10.43,-.25,z),.045,.04,lamp,8,'Y')
    for x in (-9.8,9.8):
        cylinder('static_cable_reel',(x,0,.55),.55,.4,ink,16,'Y')
        cylinder('static_cable_reel_hub',(x,0,.55),.16,.44,steel,12,'Y')
        # route high on side walls, never across the walkable floor
        cube('static_wall_cable',(x,0,3.55),(.075,14,.075),ink)
    # A few stacked tires and empty water jugs provide scale and a lived-in backroom story.
    for x,y in [(-9,2.1),(9,-2.1)]:
        for z in (.36,.95): cylinder('static_spare_tire',(x,y,z),.48,.24,ink,16)
        cylinder('static_tire_hub',(x,y,.36),.19,.25,steel,12)
    for x,y in [(-9.4,-1),(9.4,1)]:
        cylinder('static_water_drum',(x,y,.62),.34,1.22,steel,12)
        cube('static_water_label',(x,y-.34,.7),(.34,.025,.3),paper)
    # Hand-painted lane corner marks and one chalked organizer tag beside the door.
    for x in (-4.8,4.8):
        cube('static_chalk_corner',(x,0,.022),(.06,7,.018),chalk)
    text_obj('static_chalk_tag','N • 13',(-9.6,-7.73,2.35),.17,paper,(math.pi/2,0,0))
    # Camera: elevated three-quarter overview while preserving the low ceiling mood.
    camd=bpy.data.cameras.new('Underground overview'); cam=bpy.data.objects.new('Underground overview',camd); sc.collection.objects.link(cam)
    cam.location=(0,-1,31); target=Vector((0,0,0)); cam.rotation_euler=(target-Vector(cam.location)).to_track_quat('-Z','Y').to_euler(); camd.lens=38; sc.camera=cam
    ld=bpy.data.lights.new('soft ceiling fill','AREA'); lo=bpy.data.objects.new('soft ceiling fill',ld); sc.collection.objects.link(lo); lo.location=(0,0,5.6); ld.energy=900; ld.shape='DISK'; ld.size=12
    bpy.ops.wm.save_as_mainfile(filepath=UNDERGROUND)
    print('UNDERGROUND_SAVED',UNDERGROUND,'objects',len(sc.objects))

gym_additions()
underground_scene()
