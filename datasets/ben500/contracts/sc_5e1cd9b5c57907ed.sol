contract FrozenGuard {
    bool public isFrozen;

     
    function onTokenTransfer() public returns (bool) {
        if (!isFrozen && block.timestamp >= 1524801600) {
            return false;
        }
        return true;
    }
}