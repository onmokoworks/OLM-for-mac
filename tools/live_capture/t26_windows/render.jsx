/* Open one generated depth project, then run. Re-run for the other depths. */
(function(){
 var root=new File($.fileName).parent.parent,p=app.project;
 function read(n){var f=new File(root.fsName+'/'+n);if(!f.open('r'))throw Error('Missing '+n);var j=JSON.parse(f.read());f.close();return j;}
 function write(n,x){var f=new File(root.fsName+'/'+n);f.encoding='UTF-8';f.open('w');f.write(JSON.stringify(x,null,2));f.close();}
 var m=read('manifest.json'),d=p.bitsPerChannel;
 if(!p.file||p.file.fsName!==new File(root.fsName+'/type3_'+d+'bpc.aep').fsName)throw Error('Open the generated project for this depth');
 if(p.renderQueue.numItems)throw Error('Empty render queue required');
 if(!read('evidence/reopen_'+d+'.json').exact)throw Error('Missing successful reopen');
 p.gpuAccelType=GpuAccelType.SOFTWARE;app.setMultiFrameRenderingConfig(false,100);
 if((p.workingSpace!==''&&p.workingSpace!=='None')||p.linearBlending||p.linearizeWorkingSpace)throw Error('Color settings differ');
 for(var i=0;i<m.renders.length;i++){var s=m.renders[i];if(s.depth!==d)continue;
 var record='evidence/'+s.id+'.json';if(new File(root.fsName+'/'+record).exists)throw Error('Refuse overwrite '+record);
 var c=null;for(var j=1;j<=p.numItems;j++)if(p.item(j).name===s.comp)c=p.item(j);if(!c)throw Error('Missing comp');
 // Check every declared numeric/layer parameter immediately before rendering.
 var spec=null;for(var j=0;j<m.cases.length;j++)if(m.cases[j].name===s.comp)spec=m.cases[j];
 var e=c.layer(1).property('ADBE Effect Parade').property(1);
 for(var j=0;j<spec.parameters.length;j++){var v=spec.parameters[j];if(!v.state && JSON.stringify(e.property(v.index).value)!==JSON.stringify(v.value))throw Error('Changed parameter '+v.index);}
 var q=p.renderQueue.items.add(c);q.timeSpanStart=s.frame/24;q.timeSpanDuration=1/24;q.setSettings({'Quality':'Best','Resolution':'Full'});
 var om=q.outputModule(1);om.applyTemplate(s.template);om.file=new File(root.fsName+'/'+s.output);var settings=om.getSettings(GetSettingsFormat.STRING);
 var wanted=d===32?'Floating Point+':(d===16?'Trillions of Colors+':'Millions of Colors+');
 if(settings.Depth!==wanted||settings.Format!==(d===32?'Photoshop Sequence':'PNG Sequence')||settings.Crop!=='false'||settings.Resize!=='false')throw Error('Output settings not suitable: '+JSON.stringify(settings));
 if(settings.Channels!==(d===32?'RGB':'RGB + Alpha'))throw Error('Unexpected channels');
 var rec={id:s.id,ae:app.version,depth:d,gpu:Number(p.gpuAccelType),softwareEnum:Number(GpuAccelType.SOFTWARE),output:settings,render:q.getSettings(GetSettingsFormat.STRING),mfrRequested:false,mfrReadback:null};
 write(record,rec);app.purge(PurgeTarget.ALL_CACHES);p.renderQueue.render();rec.done=q.status===RQItemStatus.DONE;write(record,rec);q.remove();if(!rec.done)throw Error('Render failed');
 }
}());
