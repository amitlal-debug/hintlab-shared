 
pragma solidity ^0.8.0;

contract VehicleOwnership {
    struct Vehicle {
        uint256 vehicleId;
        string model;
        address owner;
    }

    mapping(uint256 => Vehicle) public vehicles;
    uint256 public totalVehicles;

    function addVehicle(uint256 vehicleId, string memory model) external {
        require(vehicles[vehicleId].owner == address(0), "Vehicle ID already exists");
        vehicles[vehicleId] = Vehicle(vehicleId, model, msg.sender);
        totalVehicles++;
    }
}