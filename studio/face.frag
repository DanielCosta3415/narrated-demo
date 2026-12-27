#version 330
uniform sampler2D photo;
uniform bool cavity;
uniform vec4 pose;
uniform vec4 eyes;
uniform float blink;
in vec2 uv;
in float light;
in vec2 oral;
out vec4 color;
void main() {
    if(cavity){
        float x=oral.x;
        float y=oral.y;
        float edge=1.-smoothstep(.18,.48,abs(x));
        float tongue=smoothstep(.08,.20,y)*edge;
        float tooth=(1.-smoothstep(.046,.055,y+x*x*.17))*edge;
        float groove=.8+.2*smoothstep(.0,.10,abs(fract(x*7.5)-.5));
        vec3 tissue=mix(vec3(.112,.031,.035),vec3(.48,.19,.20),tongue);
        vec3 enamel=vec3(.94,.84,.73)*(.75+.2*edge)*groove;
        color=vec4(mix(tissue,enamel,tooth*smoothstep(.03,.39,pose.z)),1.);
        return;
    }
    float rim=exp(-9000.*oral.y*oral.y)*(1.-smoothstep(.37,.52,abs(oral.x)));
    vec3 skin=texture(photo,uv).rgb;
    for(int j=0;j<2;j++) {
        vec2 eye=j==0?eyes.xy:eyes.zw;
        float scale=length(eyes.xy-eyes.zw);
        vec2 e=(uv-eye)/scale;
        float close=smoothstep(.36,.93,blink);
        float m=(1.-smoothstep(.15,.26,abs(e.x)))*(1.-smoothstep(.085,.17,abs(e.y)));
        float lid=e.y+.23*e.x*e.x;
        vec3 tone=texture(photo,vec2(uv.x, eye.y+scale*(-.138+.23*e.y))).rgb;
        tone*=1.-.77*exp(-pow(abs(lid-.065)*54.,2.));
        skin=mix(skin,tone,m*close);
    }
    color=vec4(skin*light*(1.-.19*rim),1.);
}
