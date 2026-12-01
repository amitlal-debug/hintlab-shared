contract CoinLock {
    uint public unlockTime;

     
    function lock(uint _unlockTimestamp) returns (bool) {
        if (_unlockTimestamp > block.timestamp && unlockTime == 0) {
            unlockTime = _unlockTimestamp;
            return true;
        }
        return false;
    }
}