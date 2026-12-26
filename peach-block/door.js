
/* Peach: the browser's own Home page may read and flip the main switch and set the counter on the shield, nothing else. */
runtime.onMessageExternal.addListener((request, sender, callback) => {
    if ( sender.id !== 'plmjfkmhmncmkhiccdahgkdepefifibj' ) { return; }
    const what = request?.what;
    if ( what === 'badge' ) {
        isFullyInitialized.then(( ) => {
            if ( rulesetConfig.showBlockedCount !== true ) { return; }
            browser.action.setBadgeText({ tabId: request.tab, text: request.count > 999 ? '999+' : `${request.count || ''}` }).catch(( ) => { });
        });
        return;
    }
    if ( what !== 'getDefaultFilteringMode' && what !== 'setDefaultFilteringMode' ) { return; }
    const level = request.level === 0 ? 0 : 3;
    isFullyInitialized.then(( ) => onMessage({ what, level })).then(callback);
    return true;
});
/* a profile remembers the engine's own counter, so it is switched off at every start */
if ( canShowBlockedCount ) { dnr.setExtensionActionOptions({ displayActionCountAsBadgeText: false }); }
