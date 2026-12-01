contract TUINETWORK {

     
    uint public constant LOCK_PERIOD_END = 1559347200;

     
    function isLockPeriodActive() constant returns (bool) {
        return (block.timestamp < LOCK_PERIOD_END);
    }
}