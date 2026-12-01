contract MineableM5Token {

    





    function swap(address logicAddress, uint256 amount) public returns (bool) {
        require(logicAddress.delegatecall(bytes4(keccak256("swap(uint256)")), amount));
        return true;
    }
}