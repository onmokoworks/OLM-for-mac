/* Run only while owning the AE session and with an empty project. */
(function(){
 var root=new File($.fileName).parent.parent, mf=new File(root.fsName+'/manifest.json');
 mf.open('r');var m=JSON.parse(mf.read());mf.close();
 var p=app.project;if(!p||p.numItems||p.file)throw Error('Empty unsaved project required; obtain AE ownership first.');
 function write(n,x){var f=new File(root.fsName+'/'+n);f.encoding='UTF-8';if(!f.open('w'))throw Error(f.error);f.write(JSON.stringify(x,null,2));f.close();}
 function readProperties(g){var a=[];for(var i=1;i<=g.numProperties;i++){var q=g.property(i),r={index:i,name:q.name,matchName:q.matchName};if(q.propertyType!==PropertyType.PROPERTY)r.children=readProperties(q);else if(q.propertyValueType===PropertyValueType.NO_VALUE)r.state='no_value_ui_marker';else if(q.propertyValueType===PropertyValueType.CUSTOM_VALUE)throw Error('Unexpected custom value');else r.value=q.value;a.push(r);}return a;}
 function snapshot(){var a=[];for(var i=1;i<=p.numItems;i++){var c=p.item(i);if(!(c instanceof CompItem))continue;var ls=[];for(var j=1;j<=c.numLayers;j++){var l=c.layer(j);ls.push({index:j,source:l.source.name,enabled:l.enabled,effects:readProperties(l.property('ADBE Effect Parade'))});}a.push({name:c.name,layers:ls,renderer:c.renderer});}return {depth:p.bitsPerChannel,gpu:Number(p.gpuAccelType),workingSpace:p.workingSpace,linearBlending:p.linearBlending,linearizeWorkingSpace:p.linearizeWorkingSpace,comps:a};}
 p.gpuAccelType=GpuAccelType.SOFTWARE;p.workingSpace='';p.linearBlending=false;p.linearizeWorkingSpace=false;
 var src=p.importFile(new ImportOptions(new File(root.fsName+'/footage/input.png'))),noise=p.importFile(new ImportOptions(new File(root.fsName+'/footage/noise.png')));
 src.mainSource.alphaMode=AlphaMode.STRAIGHT;noise.mainSource.alphaMode=AlphaMode.STRAIGHT;
 for(var i=0;i<m.cases.length;i++){var s=m.cases[i],c=p.items.addComp(s.name,m.width,m.height,1,2,24);c.resolutionFactor=[1,1];c.motionBlur=false;c.frameBlending=false;
 var nl=c.layers.add(s.layer_mode==='same_footage'?src:noise);nl.name='Noise Layer';nl.enabled=false;
 var l=c.layers.add(src);l.name='Input';l.quality=LayerQuality.BEST;
 var e=l.property('ADBE Effect Parade').addProperty(s.matchName);
 for(var j=0;j<s.parameters.length;j++){var v=s.parameters[j];if(v.state)continue;var prop=e.property(v.index);if(prop.name!==v.name && prop.matchName!==v.matchName)throw Error('Parameter identity mismatch '+v.index);prop.setValue(v.value);if(JSON.stringify(prop.value)!==JSON.stringify(v.value))throw Error('Parameter readback mismatch '+v.index);}
 }
 for(var d=0;d<m.depths.length;d++){var depth=m.depths[d],f=new File(root.fsName+'/type3_'+depth+'bpc.aep');if(f.exists)throw Error('Refuse overwrite '+f.fsName);p.bitsPerChannel=depth;var before=snapshot();p.save(f);p.close(CloseOptions.DO_NOT_SAVE_CHANGES);app.open(f);p=app.project;var after=snapshot();write('evidence/reopen_'+depth+'.json',{ae:app.version,before:before,after:after,exact:JSON.stringify(before)===JSON.stringify(after)});if(JSON.stringify(before)!==JSON.stringify(after))throw Error('Reopen mismatch');}
 write('evidence/build.json',{status:'built',ae:app.version,projects:3,compsPerProject:m.cases.length,requestedFrames:m.renders.length});
}());
