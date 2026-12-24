# 1.3 t mashina 15 m/s tezlikda 10 qutili uyumga uriladi
import rapier3d as r, time
w=r.PhysicsWorld(); w.gravity=r.Vec3(0,0,-9.81); w.integration_parameters.dt=1/120
def v(p): return tuple(round(float(getattr(p,a)),2) for a in 'xyz')
w.add_body(r.RigidBody.fixed(),[r.Collider.cuboid(100,100,.5).translation(r.Vec3(0,0,-.5)).friction(.8)])
B=[]
for row in range(4):
    for i in range(4-row):
        B.append(w.add_body(r.RigidBody.dynamic().translation(r.Vec3(0,(i-(3-row)/2)*.62,.3+row*.6)),[r.Collider.cuboid(.3,.3,.3).density(40).friction(.6)]))
car=w.add_body(r.RigidBody.dynamic().translation(r.Vec3(-12,0,.62)).linvel(r.Vec3(15,0,0)).ccd_enabled(True),[r.Collider.cuboid(2.2,.95,.55).density(140).friction(.05)])
t=time.time()
for i in range(240): w.step()
print('car',v(w.rigid_bodies[car].translation),'speed',v(w.rigid_bodies[car].linvel)); print('boxes',[v(w.rigid_bodies[b].translation) for b in B]); print('sec',round(time.time()-t,3))
