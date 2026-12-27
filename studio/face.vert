#version 330
uniform vec3 mouth;  // texture space x,y, width
uniform vec4 eyes;
uniform vec4 pose;   // yaw, pitch, jaw opening, rounding
uniform float blink;
uniform bool cavity;
in vec3 node;        // x, distance fraction to mouth seam, upper/lower
out vec2 uv;
out float light;
out vec2 oral;

void main() {
    float w=mouth.z;
    float lateral=(node.x-mouth.x)/w;
    float shape=max(0.,1.-4.*lateral*lateral);
    float seam=mouth.y + .008*w*cos(lateral*12.)*shape;
    float y=mix(seam, node.z>0.?1.:0., node.y);
    uv=vec2(node.x,y);
    vec2 center=(eyes.xy+eyes.zw)*.5;
    float scale=length(eyes.xy-eyes.zw);
    vec2 f=(uv-center)/scale;
    vec2 q=f-vec2(0.,.08);
    float head=1.-smoothstep(1.,1.65,length(q*vec2(.89,.61)));
    // Ellipsoidal skull with nasal bridge, cheek volume and eye sockets.
    float z=scale*(.83*sqrt(max(.002,1.-dot(q*q,vec2(.60,.26))))
        + .24*exp(-25.*f.x*f.x-9.*(f.y-.48)*(f.y-.48))
        - .09*exp(-22.*pow(abs(abs(f.x)-.5),2.)-21.*f.y*f.y));
    float d=(y-seam)/w;
    float articulation=pose.z*shape;
    float jaw=pose.z*mix(shape,1.,smoothstep(.0,.24,d))*(1.-smoothstep(.14,1.33,abs(lateral)))*(1.-smoothstep(.24,1.12,d));
    float open=pose.z*w*.184;
    // Subdivide the face at the lip seam. Rotate the jaw about the hinge.
    vec3 point=vec3(uv-center,z);
    if(node.z>0.) {
        float angle=.143*jaw;
        vec2 hinge=vec2(.39*scale,.21*scale);
        point.yz=hinge+mat2(cos(angle),-sin(angle),sin(angle),cos(angle))*(point.yz-hinge);
        point.y+=open*.78*shape*(1.-smoothstep(0.,.50,d));
    } else {
        point.y-=open*.24*shape*(1.-smoothstep(0.,.18,-d));
    }
    float lip=exp(-18.*d*d-2.7*lateral*lateral);
    point.x-=pose.w*w*.24*lateral*lip;
    point.z+=w*.065*pose.w*lip;
    // Eyelid closure, with the upper lid travelling further than the lower.
    for(int j=0;j<2;j++){
        vec2 e=j==0?eyes.xy:eyes.zw;
        vec2 t=(uv-e)/scale;
        float lid=blink*(1.-smoothstep(.13,.27,abs(t.x)))*(1.-smoothstep(.075,.16,abs(t.y)));
        point.y+=lid*scale*(.023-clamp(t.y,-.07,.07));
    }
    if(cavity) {
        point=vec3(uv-center,z-.018);
    }
    vec3 pivot=vec3(0.,0.,.32*scale);
    vec3 moved=point-pivot;
    float a=pose.x,b=pose.y;
    moved.xz=mat2(cos(a),-sin(a),sin(a),cos(a))*moved.xz;
    moved.yz=mat2(cos(b),-sin(b),sin(b),cos(b))*moved.yz;
    moved+=pivot;
    vec2 projected=center+moved.xy*(2.5-z)/(2.5-moved.z);
    vec2 coord=mix(uv,projected,head);
    light=1.+head*(.18*a*f.x+.1*b*f.y);
    oral=vec2(lateral,d);
    gl_Position=vec4(coord*2.-1.,-moved.z,1.);
}
