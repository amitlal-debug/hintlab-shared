contract MMOToken {
    mapping (address => uint256) public lockedUntil;
    address public owner;

    modifier onlyOwner() {
        require(msg.sender == owner, "Caller is not the owner");
        _;
    }

    function setLockTime(address _target, uint256 _unlockTimestamp) onlyOwner public returns (bool) {
        if (_unlockTimestamp > block.timestamp) {
            lockedUntil[_target] = _unlockTimestamp;
            return true;
        }
        return false;
    }
}