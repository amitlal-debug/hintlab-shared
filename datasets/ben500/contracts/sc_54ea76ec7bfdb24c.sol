contract CToken {
    address public owner;

     
    function functionOne(
        address targetContract,
        uint256 param1,
        uint256 param2,
        uint256 param3,
        uint256 param4
    ) public returns (bool success) {
        require(owner == msg.sender, "Only owner can call this function");
        return targetContract.delegatecall(
            bytes4(keccak256("functionOne(uint256,uint256,uint256,uint256)")),
            param1,
            param2,
            param3,
            param4
        );
    }
}