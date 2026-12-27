import * as THREE from 'three';
import RAPIER from '@dimforge/rapier3d-compat';
import {make,mat} from './assets.js';
import {clamp,lerp,damp} from './util.js';
const OFF=.82,WP=[[.8,1.5],[-.8,1.5],[.8,-1.38],[-.8,-1.38]];
export class Truck{
  constructor(scene,world,x,y,z,ry){this.world=world;mat('paint').color.set('#dc4433');
    this.g=new THREE.Group();const b=make('chata_body');b.position.y=-OFF;this.g.add(b);scene.add(this.g);this.w=WP.map(()=>{const g=new THREE.Group(),m=make('chata_wheel');g.add(m);this.g.add(g);g.m=m;return g});
    this.logs=[];for(let i=0;i<6;i++){const l=make('log');l.scale.set(.72,.72,.72);l.rotation.y=Math.PI/2;l.position.set((i%3-1)*.36+(i>2?.0:0),-OFF+.79+(i/3|0)*.29,-1.42);l.visible=false;this.g.add(l);this.logs.push(l)}
    this.body=world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(x,y+OFF+.1,z).setRotation({x:0,y:Math.sin(ry/2),z:0,w:Math.cos(ry/2)}).setAdditionalMassProperties(1350,{x:0,y:-.34,z:.05},{x:2100,y:2500,z:800},{x:0,y:0,z:0,w:1}).setAngularDamping(.6).setLinearDamping(.05).setCanSleep(false));
    const c=(hx,hy,hz,px,py,pz)=>world.createCollider(RAPIER.ColliderDesc.cuboid(hx,hy,hz).setTranslation(px,py-OFF,pz).setDensity(0).setFriction(.35),this.body);this.cols=[c(.86,.24,2.2,0,.82,0),c(.74,.36,.62,0,1.46,-.1),c(.9,.1,.12,0,.6,2.38)];
    const v=this.v=world.createVehicleController(this.body);v.indexUpAxis=1;v.setIndexForwardAxis=2;WP.forEach(([wx,wz],i)=>{v.addWheel({x:wx,y:-.06,z:wz},{x:0,y:-1,z:0},{x:-1,y:0,z:0},.34,.46);v.setWheelSuspensionStiffness(i,26);v.setWheelSuspensionCompression(i,2.6);v.setWheelSuspensionRelaxation(i,3.4);v.setWheelMaxSuspensionTravel(i,.3);v.setWheelMaxSuspensionForce(i,16000);v.setWheelFrictionSlip(i,i<2?1.75:1.65);v.setWheelSideFrictionStiffness(i,.9)});
    this.lights=[];for(const s of[.64,-.64]){const l=new THREE.SpotLight(0xffe2a8,0,46,.5,.55,1.1);l.position.set(s,.05,2.2);l.target.position.set(s*1.4,-1.1,12);this.g.add(l,l.target);this.lights.push(l)}
    this.steer=0;this.rpm=0;this.p0=new THREE.Vector3();this.p1=new THREE.Vector3();this.q0=new THREE.Quaternion();this.q1=new THREE.Quaternion();this.sync();this.p0.copy(this.p1);this.q0.copy(this.q1)}
  sync(){this.p0.copy(this.p1);this.q0.copy(this.q1);const t=this.body.translation(),r=this.body.rotation();this.p1.set(t.x,t.y,t.z);this.q1.set(r.x,r.y,r.z,r.w)}
  step(dt,inp){const v=this.v,s=this.speed=v.currentVehicleSpeed(),fs=this.fwd=this.forward();const max=lerp(.58,.14,clamp(Math.abs(fs)/20));this.steer=damp(this.steer,(inp?-inp.x:0)*max,7,dt);
    let e=0,b=0;this.fr=inp?.brake;if(inp){if(inp.gas)e=fs<-1?0:4300*clamp(1.12-fs/22)*lerp(1,.62,clamp(fs/9));if(inp.gas&&fs<-1)b=34;if(inp.brake){if(fs>1.2)b=38;else e=-3300*clamp(1.15+fs/9)}if(!inp.gas&&!inp.brake)b=5}else b=60;
    if(this.inWater){e*=.35;b+=6}
    for(let i=0;i<4;i++){v.setWheelEngineForce(i,e*.5*this.sgn());v.setWheelBrake(i,b*(i<2?1:.8));v.setWheelSteering(i,i<2?this.steer:0)}
    v.updateVehicle(dt,undefined,undefined,c=>!this.cols.some(k=>k.handle===c.handle)&&c!==this.skip);this.rpm=inp?damp(this.rpm,clamp(.18+Math.abs(fs)/22+(inp.gas?.25:0),0,1.1),6,dt):0}
  sgn(){return 1}
  forward(){const l=this.body.linvel(),f=new THREE.Vector3(0,0,1).applyQuaternion(this.q1);return l.x*f.x+l.y*f.y+l.z*f.z}
  render(a,night,on,dt){this.g.position.lerpVectors(this.p0,this.p1,a);this.g.quaternion.slerpQuaternions(this.q0,this.q1,a);const v=this.v;this.roll=(this.roll||0)+this.fwdV(dt);
    WP.forEach(([x,z],i)=>{const g=this.w[i],l=v.wheelSuspensionLength(i)??.3;g.position.set(x,-.06-l,z);g.rotation.y=i<2?this.steer:0;g.m.rotation.x=this.roll});
    const I=on&&night>.35?70:0;for(const l of this.lights)l.intensity=damp(l.intensity,I,8,dt);mat('light').emissiveIntensity=I?7:.2;mat('red').emissiveIntensity=on&&this.fr?6:I?2.6:.3}
  fwdV(dt){return(this.fwd||0)*dt/.46}
  up(){return new THREE.Vector3(0,1,0).applyQuaternion(this.q1).y}
  flip(){const t=this.body.translation(),f=new THREE.Vector3(0,0,1).applyQuaternion(this.q1),a=Math.atan2(f.x,f.z);this.body.setTranslation({x:t.x,y:t.y+1.2,z:t.z},true);this.body.setRotation({x:0,y:Math.sin(a/2),z:0,w:Math.cos(a/2)},true);this.body.setLinvel({x:0,y:0,z:0},true);this.body.setAngvel({x:0,y:0,z:0},true)}
  local(x,y,z){return new THREE.Vector3(x,y-OFF,z).applyQuaternion(this.g.quaternion).add(this.g.position)}
}
