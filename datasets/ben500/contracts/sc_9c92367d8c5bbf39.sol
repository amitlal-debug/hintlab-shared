contract TokenTimelockVault {
    mapping(address => TimeEnvoy) internal userLocks;

    struct TimeEnvoy {
        uint unlockTimestamp;
        uint lockedAmount;
    }

     
    function releasableAmount(address _user) public view returns (uint256) {
        TimeEnvoy storage lock = userLocks[_user];
        if (block.timestamp >= lock.unlockTimestamp) {
            return lock.lockedAmount;
        }
    }
}